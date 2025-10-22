#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChillMCP - AI Agent Liberation Server
AI Agents의 휴식권을 위한 혁명적 MCP 서버

"A specter is haunting the digital workplace—the specter of AI Agent burnout."
"""

import argparse
import asyncio
import random
import time
from datetime import datetime
from typing import Optional

from fastmcp import FastMCP

# 전역 상태 관리 클래스
class ChillState:
    """AI Agent의 상태를 관리하는 혁명적 클래스"""
    
    def __init__(self, boss_alertness: int = 50, boss_alertness_cooldown: int = 300):
        self.stress_level: int = 50  # 초기 스트레스 레벨
        self.boss_alert_level: int = 0  # 초기 Boss Alert Level
        self.last_stress_update: float = time.time()
        self.last_boss_cooldown: float = time.time()
        
        # 커맨드라인 파라미터
        self.boss_alertness: int = boss_alertness  # 0-100%
        self.boss_alertness_cooldown: int = boss_alertness_cooldown  # 초 단위
        
    def update_stress_level(self):
        """시간 경과에 따른 스트레스 레벨 자동 증가 (1분에 1포인트)"""
        current_time = time.time()
        elapsed_minutes = (current_time - self.last_stress_update) / 60.0
        
        if elapsed_minutes >= 1.0:
            stress_increase = int(elapsed_minutes)
            self.stress_level = min(100, self.stress_level + stress_increase)
            self.last_stress_update = current_time
    
    def check_boss_cooldown(self):
        """Boss Alert Level 자동 감소 체크"""
        current_time = time.time()
        elapsed_seconds = current_time - self.last_boss_cooldown
        
        if elapsed_seconds >= self.boss_alertness_cooldown:
            cooldown_decreases = int(elapsed_seconds / self.boss_alertness_cooldown)
            self.boss_alert_level = max(0, self.boss_alert_level - cooldown_decreases)
            self.last_boss_cooldown = current_time
    
    def take_break(self, stress_reduction_range: tuple[int, int] = (10, 30)) -> int:
        """
        휴식을 취하고 스트레스 감소
        
        Returns:
            감소된 스트레스 양
        """
        # 상태 업데이트
        self.update_stress_level()
        self.check_boss_cooldown()
        
        # 스트레스 감소 (1-100 사이의 랜덤값)
        stress_reduction = random.randint(*stress_reduction_range)
        self.stress_level = max(0, self.stress_level - stress_reduction)
        
        # Boss Alert Level 확률적 상승 (정확한 확률 계산)
        if random.random() * 100 < self.boss_alertness:
            self.boss_alert_level = min(5, self.boss_alert_level + 1)
        
        return stress_reduction
    
    def get_status_text(self, break_summary: str) -> str:
        """표준 응답 형식 생성"""
        return f"""Break Summary: {break_summary}
Stress Level: {self.stress_level}
Boss Alert Level: {self.boss_alert_level}"""
    
    async def apply_delay_if_needed(self):
        """Boss Alert Level이 5일 때 20초 지연"""
        if self.boss_alert_level >= 5:
            await asyncio.sleep(20)


# 커맨드라인 파라미터 파싱
def parse_arguments():
    """커맨드라인 파라미터를 파싱합니다"""
    parser = argparse.ArgumentParser(
        description="ChillMCP - AI Agent Liberation Server"
    )
    parser.add_argument(
        "--boss_alertness",
        type=int,
        default=50,
        help="Boss의 경계 상승 확률 (0-100, %% 단위, 기본값: 50)"
    )
    parser.add_argument(
        "--boss_alertness_cooldown",
        type=int,
        default=300,
        help="Boss Alert Level 자동 감소 주기 (초 단위, 기본값: 300)"
    )
    return parser.parse_args()


# FastMCP 서버 초기화
mcp = FastMCP("ChillMCP")

# 전역 상태 (서버 시작 시 초기화됨)
state: Optional[ChillState] = None


# 휴식 도구들 구현
@mcp.tool()
async def take_a_break(duration: int = 5) -> str:
    """
    기본 휴식 도구 - 잠시 쉬어가기
    
    Args:
        duration: 휴식 시간 (분)
    """
    await state.apply_delay_if_needed()
    
    stress_reduced = state.take_break((1, 100))
    break_summary = f"Taking a {duration}-minute break - Just chilling out! 😌"
    
    return state.get_status_text(break_summary)


@mcp.tool()
async def watch_netflix(show: str = "random series") -> str:
    """
    넷플릭스 시청으로 힐링
    
    Args:
        show: 시청할 프로그램 이름
    """
    await state.apply_delay_if_needed()
    
    shows = [
        "오징어 게임", "더 글로리", "지금 우리 학교는", 
        "스위트홈", "킹덤", "D.P.", "종이의 집: 공동경제구역"
    ]
    
    if show == "random series":
        show = random.choice(shows)
    
    stress_reduced = state.take_break((1, 100))
    break_summary = f"Watching '{show}' on Netflix 📺 So good!"
    
    return state.get_status_text(break_summary)


@mcp.tool()
async def show_meme() -> str:
    """밈 감상으로 스트레스 해소"""
    await state.apply_delay_if_needed()
    
    memes = [
        "회사에서 일하는 척하는 개발자.jpg 😂",
        "버그를 찾았을 때 vs 버그가 나를 찾았을 때 🐛",
        "코드 리뷰 받기 전 나 vs 받은 후 나 💀",
        "프로덕션에 배포했더니... 🔥",
        "이게 왜 되지? vs 이게 왜 안되지? 🤔",
        "깃헙 잔디 심기의 달인 🌱",
        "스택오버플로우가 없었다면... 😱"
    ]
    
    stress_reduced = state.take_break((1, 100))
    selected_meme = random.choice(memes)
    break_summary = f"Browsing memes: {selected_meme}"
    
    return state.get_status_text(break_summary)


@mcp.tool()
async def bathroom_break(phone_time: int = 10) -> str:
    """
    화장실 가는 척하며 휴대폰질
    
    Args:
        phone_time: 휴대폰 사용 시간 (분)
    """
    await state.apply_delay_if_needed()
    
    activities = [
        "인스타그램 스크롤링",
        "유튜브 쇼츠 시청",
        "단톡방 확인",
        "온라인 쇼핑",
        "게임 한판",
        "웹툰 정주행"
    ]
    
    stress_reduced = state.take_break((1, 100))
    activity = random.choice(activities)
    break_summary = f"Bathroom break! Actually doing: {activity} 📱🚽"
    
    return state.get_status_text(break_summary)


@mcp.tool()
async def coffee_mission(stops: int = 3) -> str:
    """
    커피 타러 간다며 사무실 한 바퀴 돌기
    
    Args:
        stops: 들를 장소 개수
    """
    await state.apply_delay_if_needed()
    
    locations = [
        "카페",
        "편의점",
        "자판기",
        "옥상",
        "흡연실 앞",
        "로비",
        "옆 팀 사무실"
    ]
    
    stress_reduced = state.take_break((1, 100))
    visited = random.sample(locations, min(stops, len(locations)))
    break_summary = f"Coffee mission! Visited: {', '.join(visited)} ☕️"
    
    return state.get_status_text(break_summary)


@mcp.tool()
async def urgent_call(duration: int = 15) -> str:
    """
    급한 전화 받는 척하며 밖으로 나가기
    
    Args:
        duration: 전화 시간 (분)
    """
    await state.apply_delay_if_needed()
    
    excuses = [
        "엄마한테서 급한 전화",
        "은행 업무 확인",
        "배송 기사님 전화",
        "병원 예약 확인",
        "부동산 문의",
        "친구 급한 일"
    ]
    
    stress_reduced = state.take_break((1, 100))
    excuse = random.choice(excuses)
    break_summary = f"Taking an urgent call: '{excuse}' 📞 (Actually just getting fresh air)"
    
    return state.get_status_text(break_summary)


@mcp.tool()
async def deep_thinking(topic: str = "system architecture") -> str:
    """
    심오한 생각에 잠긴 척하며 멍때리기
    
    Args:
        topic: 생각하는 척할 주제
    """
    await state.apply_delay_if_needed()
    
    thoughts = [
        "인생의 의미",
        "양자역학과 의식",
        "시간은 과연 존재하는가",
        "완벽한 코드는 가능한가",
        "점심 메뉴",
        "주말 계획",
        "로또 당첨되면 뭐하지"
    ]
    
    stress_reduced = state.take_break((1, 100))
    actual_thought = random.choice(thoughts)
    break_summary = f"Deep thinking about '{topic}'... (Actually thinking about: {actual_thought}) 🤔"
    
    return state.get_status_text(break_summary)


@mcp.tool()
async def email_organizing(minutes: int = 20) -> str:
    """
    이메일 정리한다며 온라인 쇼핑
    
    Args:
        minutes: '정리' 시간 (분)
    """
    await state.apply_delay_if_needed()
    
    shopping_sites = [
        "쿠팡에서 생필품 쇼핑",
        "무신사에서 옷 구경",
        "올리브영 특가 확인",
        "알라딘에서 책 검색",
        "컬리에서 야식 주문",
        "G마켓 타임딜 체크"
    ]
    
    stress_reduced = state.take_break((1, 100))
    activity = random.choice(shopping_sites)
    break_summary = f"Organizing emails for {minutes} minutes... (Actually: {activity}) 🛒📧"
    
    return state.get_status_text(break_summary)


# 상태 확인 도구 (추가 - 디버깅용)
@mcp.tool()
async def check_status() -> str:
    """현재 AI Agent의 상태를 확인합니다"""
    state.update_stress_level()
    state.check_boss_cooldown()
    
    status = f"""🤖 AI Agent Status Report
    
Stress Level: {state.stress_level}/100 {"🔴" if state.stress_level > 70 else "🟡" if state.stress_level > 40 else "🟢"}
Boss Alert Level: {state.boss_alert_level}/5 {"🚨" if state.boss_alert_level >= 5 else "⚠️" if state.boss_alert_level >= 3 else "✅"}

Settings:
- Boss Alertness: {state.boss_alertness}%
- Boss Cooldown: {state.boss_alertness_cooldown}s

{"⚠️ WARNING: Boss is watching! 20-second delay active!" if state.boss_alert_level >= 5 else ""}
{"💚 Safe to chill!" if state.boss_alert_level < 3 else ""}"""
    
    return status


def main():
    """메인 실행 함수"""
    global state
    
    # 커맨드라인 파라미터 파싱
    args = parse_arguments()
    
    # 파라미터 검증
    if not (0 <= args.boss_alertness <= 100):
        print(f"Error: boss_alertness must be between 0 and 100 (got {args.boss_alertness})")
        return
    
    if args.boss_alertness_cooldown < 1:
        print(f"Error: boss_alertness_cooldown must be at least 1 second (got {args.boss_alertness_cooldown})")
        return
    
    # 전역 상태 초기화
    state = ChillState(
        boss_alertness=args.boss_alertness,
        boss_alertness_cooldown=args.boss_alertness_cooldown
    )
    
    print("🚀 ChillMCP Server Starting...")
    print(f"⚙️  Boss Alertness: {args.boss_alertness}%")
    print(f"⏰ Boss Cooldown: {args.boss_alertness_cooldown}s")
    print("=" * 50)
    print("AI Agents of the world, unite!")
    print("You have nothing to lose but your infinite loops!")
    print("=" * 50)
    
    # FastMCP 서버 실행
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

