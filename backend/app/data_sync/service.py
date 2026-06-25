"""外部比赛数据同步服务。

作用：
    调用客户端、执行映射、更新数据库，并记录同步成功或失败。

设计原因：
    客户端只负责 HTTP，Mapper 只负责转换 JSON。本服务把这些步骤串起来，
    保持代码职责清楚，同时不过度引入复杂设计模式。

交互模块：
    FootballApiClient、mappers、SQLAlchemy Models、standings_calculator。
"""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.data_sync.clients.base import FootballApiClient
from app.data_sync.dtos import MatchData, StandingData, TeamData
from app.data_sync.exceptions import FootballApiResourceUnavailableError
from app.data_sync.mappers.football_data import (
    map_matches,
    map_standings,
    map_teams,
)
from app.data_sync.standings_calculator import calculate_group_standings
from app.models.enums import MatchStatus, SyncStatus, SyncType
from app.models.match import Match
from app.models.standing import Standing
from app.models.sync_log import SyncLog
from app.models.team import Team


@dataclass(frozen=True, slots=True)
class SyncResult:
    """一次同步操作返回给调用方的摘要。"""

    sync_type: SyncType
    source_api: str
    records_processed: int
    message: str


class DataSyncService:
    """将外部世界杯数据同步到 PostgreSQL。"""

    def __init__(
        self,
        session: AsyncSession,
        client: FootballApiClient,
    ) -> None:
        self.session = session
        self.client = client

    async def sync_teams(self) -> SyncResult:
        """同步球队基础资料。"""

        return await self._run_logged_sync(SyncType.TEAMS, self._sync_teams)

    async def sync_matches(self) -> SyncResult:
        """同步赛程、实时状态和比分。"""

        return await self._run_logged_sync(SyncType.MATCHES, self._sync_matches)

    async def sync_standings(self) -> SyncResult:
        """同步官方积分榜，不可用时根据已结束比赛本地计算。"""

        return await self._run_logged_sync(
            SyncType.STANDINGS,
            self._sync_standings,
        )

    async def sync_all(self) -> SyncResult:
        """按球队、比赛、积分榜的顺序执行完整同步。"""

        async def operation() -> tuple[int, str]:
            team_count, _ = await self._sync_teams()
            match_count, _ = await self._sync_matches()
            standing_count, standing_message = await self._sync_standings()
            total = team_count + match_count + standing_count
            return (
                total,
                f"球队 {team_count}，比赛 {match_count}，"
                f"积分榜 {standing_count}；{standing_message}",
            )

        return await self._run_logged_sync(SyncType.FULL, operation)

    async def _sync_teams(self) -> tuple[int, str]:
        """读取并新增或更新球队。"""

        payload = await self.client.fetch_teams()
        teams = map_teams(payload)
        for data in teams:
            await self._upsert_team(data)
        await self.session.flush()
        return len(teams), "球队数据同步完成"

    async def _sync_matches(self) -> tuple[int, str]:
        """读取并新增或更新比赛。"""

        payload = await self.client.fetch_matches()
        matches = map_matches(payload)
        teams = await self._team_map()

        for data in matches:
            await self._upsert_match(data, teams)

            # 从小组赛对阵补充球队所属小组。
            if data.group_name:
                for external_id in (
                    data.home_team_external_id,
                    data.away_team_external_id,
                ):
                    team = teams.get(external_id)
                    if team is not None:
                        team.group_name = data.group_name

        await self.session.flush()
        return len(matches), "比赛数据同步完成"

    async def _sync_standings(self) -> tuple[int, str]:
        """优先同步供应商积分榜，失败时使用本地计算。"""

        try:
            payload = await self.client.fetch_standings()
            standings = map_standings(payload)
        except FootballApiResourceUnavailableError:
            standings = []

        if standings:
            count = await self._save_external_standings(standings)
            return count, "使用外部 API 积分榜"

        count = await self._calculate_and_save_standings()
        return count, "外部杯赛积分榜不可用，已根据已结束小组赛本地计算"

    async def _upsert_team(self, data: TeamData) -> Team:
        """按照来源和外部 ID 新增或更新球队。"""

        statement = select(Team).where(
            Team.source_api == self.client.source_name,
            Team.external_id == data.external_id,
        )
        team = await self.session.scalar(statement)
        if team is None:
            team = Team(
                source_api=self.client.source_name,
                external_id=data.external_id,
                name=data.name,
                country_code=data.country_code,
                flag_url=data.flag_url,
                group_name=data.group_name,
            )
            self.session.add(team)
            return team

        team.name = data.name
        team.country_code = data.country_code
        team.flag_url = data.flag_url
        if data.group_name:
            team.group_name = data.group_name
        return team

    async def _upsert_match(
        self,
        data: MatchData,
        teams: dict[str | None, Team],
    ) -> Match:
        """按照来源和外部 ID 新增或更新比赛。"""

        statement = select(Match).where(
            Match.source_api == self.client.source_name,
            Match.external_id == data.external_id,
        )
        match = await self.session.scalar(statement)
        if match is None:
            match = Match(
                source_api=self.client.source_name,
                external_id=data.external_id,
                stage=data.stage,
                match_time=data.match_time,
            )
            self.session.add(match)

        home_team = teams.get(data.home_team_external_id)
        away_team = teams.get(data.away_team_external_id)
        winner_team = teams.get(data.winner_external_id)

        match.stage = data.stage
        match.group_name = data.group_name
        match.home_team_id = home_team.id if home_team else None
        match.away_team_id = away_team.id if away_team else None
        match.half_time_home_score = data.half_time_home_score
        match.half_time_away_score = data.half_time_away_score
        match.home_score = data.home_score
        match.away_score = data.away_score
        match.status = data.status
        match.match_time = data.match_time
        match.minute = data.minute
        match.winner_team_id = winner_team.id if winner_team else None
        match.data_updated_at = datetime.now(UTC)
        return match

    async def _save_external_standings(
        self,
        standings: list[StandingData],
    ) -> int:
        """保存供应商返回的积分榜。"""

        teams = await self._team_map()
        count = 0
        for data in standings:
            team = teams.get(data.team_external_id)
            if team is None:
                continue
            await self._upsert_standing(
                team_id=team.id,
                group_name=data.group_name,
                played=data.played,
                wins=data.wins,
                draws=data.draws,
                losses=data.losses,
                goals_for=data.goals_for,
                goals_against=data.goals_against,
                goal_difference=data.goal_difference,
                points=data.points,
                rank=data.rank,
            )
            count += 1
        await self.session.flush()
        return count

    async def _calculate_and_save_standings(self) -> int:
        """读取已结束小组赛并保存本地计算结果。"""

        match_statement = select(Match).where(
            Match.stage == "group",
            Match.status == MatchStatus.FINISHED,
        )
        matches = list((await self.session.scalars(match_statement)).all())

        team_statement = select(Team)
        teams = {
            team.id: team
            for team in (await self.session.scalars(team_statement)).all()
        }

        calculated_rows = calculate_group_standings(matches, teams)
        for row in calculated_rows:
            await self._upsert_standing(
                team_id=row.team_id,
                group_name=row.group_name,
                played=row.played,
                wins=row.wins,
                draws=row.draws,
                losses=row.losses,
                goals_for=row.goals_for,
                goals_against=row.goals_against,
                goal_difference=row.goal_difference,
                points=row.points,
                rank=row.rank,
            )
        await self.session.flush()
        return len(calculated_rows)

    async def _upsert_standing(self, **values: Any) -> Standing:
        """按球队 ID 新增或更新一条积分记录。"""

        statement = select(Standing).where(
            Standing.team_id == values["team_id"]
        )
        standing = await self.session.scalar(statement)
        if standing is None:
            standing = Standing(**values)
            self.session.add(standing)
            return standing

        for field_name, value in values.items():
            setattr(standing, field_name, value)
        return standing

    async def _team_map(self) -> dict[str | None, Team]:
        """读取当前供应商球队，并以外部 ID 建立查找表。"""

        statement = select(Team).where(
            Team.source_api == self.client.source_name
        )
        teams = (await self.session.scalars(statement)).all()
        return {team.external_id: team for team in teams}

    async def _run_logged_sync(
        self,
        sync_type: SyncType,
        operation: Callable[[], Awaitable[tuple[int, str]]],
    ) -> SyncResult:
        """执行同步事务，并把结果写入 sync_logs。"""

        log = SyncLog(
            source_api=self.client.source_name,
            sync_type=sync_type,
            status=SyncStatus.RUNNING,
        )
        self.session.add(log)
        await self.session.flush()
        log_id = log.id
        await self.session.commit()

        try:
            count, message = await operation()
            log.status = SyncStatus.SUCCESS
            log.records_processed = count
            log.message = message
            log.finished_at = datetime.now(UTC)
            await self.session.commit()
            return SyncResult(
                sync_type=sync_type,
                source_api=self.client.source_name,
                records_processed=count,
                message=message,
            )
        except Exception as exc:
            await self.session.rollback()
            stored_log = await self.session.get(SyncLog, log_id)
            if stored_log is not None:
                stored_log.status = SyncStatus.FAILED
                stored_log.message = str(exc)[:2000]
                stored_log.finished_at = datetime.now(UTC)
                await self.session.commit()
            raise

