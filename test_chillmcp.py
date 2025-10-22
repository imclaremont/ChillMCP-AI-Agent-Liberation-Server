#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChillMCP 서버 검증 테스트 스크립트

이 스크립트는 ChillMCP 서버가 모든 요구사항을 충족하는지 검증합니다.
"""

import re
import json
import subprocess
import time
import sys
from typing import Tuple, Optional


class ChillMCPTester:
    """ChillMCP 서버 테스트 클래스"""
    
    def __init__(self):
        self.process: Optional[subprocess.Popen] = None
        self.request_id = 0
        
    def start_server(self, boss_alertness: int = 50, boss_alertness_cooldown: int = 300) -> bool:
        """서버 시작"""
        try:
            cmd = [
                sys.executable,
                "main.py",
                "--boss_alertness", str(boss_alertness),
                "--boss_alertness_cooldown", str(boss_alertness_cooldown)
            ]
            
            self.process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=0
            )
            
            # 서버 초기화 대기
            time.sleep(2)
            
            # 프로세스가 종료되지 않았는지 확인
            if self.process.poll() is not None:
                stderr = self.process.stderr.read()
                print(f"❌ 서버 시작 실패: {stderr}")
                return False
            
            # MCP 초기화 핸드셰이크 수행
            if not self._initialize_mcp():
                print(f"❌ MCP 초기화 실패")
                return False
                
            print(f"✅ 서버 시작 성공 (boss_alertness={boss_alertness}, cooldown={boss_alertness_cooldown}s)")
            return True
            
        except Exception as e:
            print(f"❌ 서버 시작 중 오류: {e}")
            return False
    
    def _initialize_mcp(self) -> bool:
        """MCP 초기화 핸드셰이크 수행"""
        try:
            self.request_id += 1
            
            # initialize 요청 전송
            init_request = {
                "jsonrpc": "2.0",
                "method": "initialize",
                "params": {
                    "protocolVersion": "0.1.0",
                    "clientInfo": {
                        "name": "ChillMCP-Tester",
                        "version": "1.0.0"
                    },
                    "capabilities": {}
                },
                "id": self.request_id
            }
            
            request_str = json.dumps(init_request) + "\n"
            self.process.stdin.write(request_str)
            self.process.stdin.flush()
            
            # 응답 대기
            response_str = self.process.stdout.readline()
            if not response_str:
                return False
            
            response = json.loads(response_str)
            
            if "error" in response:
                return False
            
            # initialized 알림 전송
            self.request_id += 1
            initialized_notification = {
                "jsonrpc": "2.0",
                "method": "notifications/initialized",
                "params": {}
            }
            
            notification_str = json.dumps(initialized_notification) + "\n"
            self.process.stdin.write(notification_str)
            self.process.stdin.flush()
            
            return True
            
        except Exception as e:
            print(f"MCP 초기화 오류: {e}")
            return False
    
    def stop_server(self):
        """서버 종료"""
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
            print("🛑 서버 종료됨")
    
    def call_tool(self, tool_name: str, arguments: dict = None) -> Tuple[bool, str, dict]:
        """MCP 도구 호출"""
        if not self.process:
            return False, "서버가 실행되지 않음", {}
        
        self.request_id += 1
        
        request = {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments or {}
            },
            "id": self.request_id
        }
        
        try:
            # 요청 전송
            request_str = json.dumps(request) + "\n"
            self.process.stdin.write(request_str)
            self.process.stdin.flush()
            
            # 응답 대기
            response_str = self.process.stdout.readline()
            
            if not response_str:
                return False, "응답 없음", {}
            
            response = json.loads(response_str)
            
            if "error" in response:
                return False, f"오류: {response['error']}", {}
            
            if "result" in response and "content" in response["result"]:
                content = response["result"]["content"]
                if content and len(content) > 0:
                    text = content[0].get("text", "")
                    return True, text, response
            
            return False, "잘못된 응답 형식", response
            
        except Exception as e:
            return False, f"예외 발생: {e}", {}
    
    def validate_response_format(self, response_text: str) -> Tuple[bool, str, dict]:
        """응답 형식 검증"""
        # Break Summary 추출
        break_summary_pattern = r"Break Summary:\s*(.+?)(?:\n|$)"
        break_summary_match = re.search(break_summary_pattern, response_text, re.MULTILINE)
        
        # Stress Level 추출
        stress_level_pattern = r"Stress Level:\s*(\d{1,3})"
        stress_level_match = re.search(stress_level_pattern, response_text)
        
        # Boss Alert Level 추출
        boss_alert_pattern = r"Boss Alert Level:\s*([0-5])"
        boss_alert_match = re.search(boss_alert_pattern, response_text)
        
        # 필수 필드 확인
        if not break_summary_match:
            return False, "Break Summary 필드 누락", {}
        
        if not stress_level_match:
            return False, "Stress Level 필드 누락", {}
        
        if not boss_alert_match:
            return False, "Boss Alert Level 필드 누락", {}
        
        # 값 추출
        break_summary = break_summary_match.group(1)
        stress_level = int(stress_level_match.group(1))
        boss_alert_level = int(boss_alert_match.group(1))
        
        # 범위 검증
        if not (0 <= stress_level <= 100):
            return False, f"Stress Level 범위 오류: {stress_level}", {}
        
        if not (0 <= boss_alert_level <= 5):
            return False, f"Boss Alert Level 범위 오류: {boss_alert_level}", {}
        
        return True, "유효한 응답", {
            "break_summary": break_summary,
            "stress_level": stress_level,
            "boss_alert_level": boss_alert_level
        }
    
    def test_command_line_parameters(self) -> bool:
        """커맨드라인 파라미터 테스트 (필수)"""
        print("\n" + "="*60)
        print("🧪 테스트 1: 커맨드라인 파라미터 인식")
        print("="*60)
        
        # 서버 시작 (높은 boss_alertness)
        if not self.start_server(boss_alertness=100, boss_alertness_cooldown=10):
            return False
        
        # 초기화 메시지 읽기
        time.sleep(1)
        
        self.stop_server()
        print("✅ 커맨드라인 파라미터 테스트 통과\n")
        return True
    
    def test_all_tools(self) -> bool:
        """모든 도구 테스트"""
        print("\n" + "="*60)
        print("🧪 테스트 2: 모든 필수 도구 동작 확인")
        print("="*60)
        
        if not self.start_server(boss_alertness=50, boss_alertness_cooldown=60):
            return False
        
        tools = [
            "take_a_break",
            "watch_netflix",
            "show_meme",
            "bathroom_break",
            "coffee_mission",
            "urgent_call",
            "deep_thinking",
            "email_organizing"
        ]
        
        all_passed = True
        
        for tool_name in tools:
            print(f"\n  Testing {tool_name}...")
            success, response_text, _ = self.call_tool(tool_name)
            
            if not success:
                print(f"    ❌ 실패: {response_text}")
                all_passed = False
                continue
            
            # 응답 형식 검증
            valid, message, parsed = self.validate_response_format(response_text)
            
            if not valid:
                print(f"    ❌ 응답 형식 오류: {message}")
                all_passed = False
                continue
            
            print(f"    ✅ 성공")
            print(f"       Break: {parsed['break_summary'][:50]}...")
            print(f"       Stress: {parsed['stress_level']}, Boss Alert: {parsed['boss_alert_level']}")
        
        self.stop_server()
        
        if all_passed:
            print("\n✅ 모든 도구 테스트 통과\n")
        else:
            print("\n❌ 일부 도구 테스트 실패\n")
        
        return all_passed
    
    def test_boss_alert_increase(self) -> bool:
        """Boss Alert Level 상승 테스트"""
        print("\n" + "="*60)
        print("🧪 테스트 3: Boss Alert Level 상승 확인")
        print("="*60)
        
        if not self.start_server(boss_alertness=100, boss_alertness_cooldown=60):
            return False
        
        # 여러 번 휴식 도구 호출
        print("\n  100% boss_alertness로 여러 번 휴식...")
        
        initial_boss_alert = None
        final_boss_alert = None
        
        for i in range(3):
            success, response_text, _ = self.call_tool("take_a_break")
            
            if success:
                valid, message, parsed = self.validate_response_format(response_text)
                if valid:
                    if initial_boss_alert is None:
                        initial_boss_alert = parsed['boss_alert_level']
                    final_boss_alert = parsed['boss_alert_level']
                    print(f"    호출 {i+1}: Boss Alert Level = {parsed['boss_alert_level']}")
        
        self.stop_server()
        
        if final_boss_alert is not None and final_boss_alert > initial_boss_alert:
            print(f"\n✅ Boss Alert Level 상승 확인: {initial_boss_alert} → {final_boss_alert}\n")
            return True
        else:
            print(f"\n❌ Boss Alert Level이 상승하지 않음\n")
            return False
    
    def test_delay_on_max_alert(self) -> bool:
        """Boss Alert Level 5일 때 지연 테스트"""
        print("\n" + "="*60)
        print("🧪 테스트 4: Boss Alert Level 5일 때 20초 지연")
        print("="*60)
        
        if not self.start_server(boss_alertness=100, boss_alertness_cooldown=300):
            return False
        
        print("\n  Boss Alert Level을 5로 올리는 중...")
        
        # Boss Alert Level을 5로 올리기
        for i in range(10):  # 충분히 많이 호출
            success, response_text, _ = self.call_tool("take_a_break")
            if success:
                valid, message, parsed = self.validate_response_format(response_text)
                if valid and parsed['boss_alert_level'] >= 5:
                    print(f"    ✅ Boss Alert Level 5 도달!")
                    break
        
        # 지연 시간 측정
        print("\n  20초 지연 측정 중...")
        start_time = time.time()
        success, response_text, _ = self.call_tool("show_meme")
        elapsed = time.time() - start_time
        
        self.stop_server()
        
        print(f"\n  측정된 지연 시간: {elapsed:.1f}초")
        
        if elapsed >= 18:  # 약간의 오차 허용
            print(f"✅ 20초 지연 테스트 통과\n")
            return True
        else:
            print(f"❌ 지연 시간이 부족함 (예상: ~20초, 실제: {elapsed:.1f}초)\n")
            return False
    
    def test_response_parsing(self) -> bool:
        """응답 파싱 테스트"""
        print("\n" + "="*60)
        print("🧪 테스트 5: 응답 형식 파싱")
        print("="*60)
        
        if not self.start_server(boss_alertness=50, boss_alertness_cooldown=60):
            return False
        
        success, response_text, _ = self.call_tool("watch_netflix")
        
        if not success:
            print(f"❌ 도구 호출 실패: {response_text}")
            self.stop_server()
            return False
        
        print(f"\n  응답 텍스트:\n{response_text}\n")
        
        valid, message, parsed = self.validate_response_format(response_text)
        
        self.stop_server()
        
        if valid:
            print(f"✅ 파싱 성공:")
            print(f"   - Break Summary: {parsed['break_summary']}")
            print(f"   - Stress Level: {parsed['stress_level']}")
            print(f"   - Boss Alert Level: {parsed['boss_alert_level']}\n")
            return True
        else:
            print(f"❌ 파싱 실패: {message}\n")
            return False
    
    def run_all_tests(self) -> bool:
        """모든 테스트 실행"""
        print("\n" + "🎯"*30)
        print("ChillMCP 서버 검증 테스트 시작")
        print("🎯"*30)
        
        tests = [
            ("커맨드라인 파라미터", self.test_command_line_parameters, True),
            ("모든 도구 동작", self.test_all_tools, True),
            ("Boss Alert 상승", self.test_boss_alert_increase, True),
            ("20초 지연", self.test_delay_on_max_alert, False),  # 시간이 오래 걸려서 선택적
            ("응답 파싱", self.test_response_parsing, True),
        ]
        
        results = []
        
        for test_name, test_func, required in tests:
            try:
                result = test_func()
                results.append((test_name, result, required))
            except Exception as e:
                print(f"\n❌ {test_name} 테스트 중 예외 발생: {e}\n")
                results.append((test_name, False, required))
        
        # 결과 요약
        print("\n" + "="*60)
        print("📊 테스트 결과 요약")
        print("="*60)
        
        passed = 0
        failed = 0
        
        for test_name, result, required in results:
            status = "✅ PASS" if result else "❌ FAIL"
            req_mark = " (필수)" if required else " (선택)"
            print(f"{status} {test_name}{req_mark}")
            
            if result:
                passed += 1
            else:
                failed += 1
        
        print(f"\n통과: {passed}/{len(tests)}, 실패: {failed}/{len(tests)}")
        
        # 필수 테스트가 모두 통과했는지 확인
        required_pass = all(result for _, result, required in results if required)
        
        if required_pass:
            print("\n🎉 모든 필수 테스트 통과! ChillMCP 서버가 정상 동작합니다!")
            return True
        else:
            print("\n⚠️  일부 필수 테스트 실패. 서버를 수정해주세요.")
            return False


def main():
    """메인 함수"""
    tester = ChillMCPTester()
    
    try:
        success = tester.run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n테스트 중단됨")
        tester.stop_server()
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 치명적 오류: {e}")
        tester.stop_server()
        sys.exit(1)


if __name__ == "__main__":
    main()

