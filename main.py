"""
AI 리서치 어시스턴트 메인 실행 파일

실행 예시:
    $ python main.py
    
    ============================================================
    AI 어시스턴트에 오신 것을 환영합니다!
    'quit', 'exit', 또는 '종료'를 입력하면 대화를 종료할 수 있습니다.
    ============================================================
    
    사용자: 안녕하세요!
    AI: 안녕하세요! 무엇을 도와드릴까요?
    
    사용자: Python에 대해 알려주세요
    AI: Python은 고수준 프로그래밍 언어로...
    
    사용자: quit
    ============================================================
    대화를 종료합니다. 안녕히 가세요!
    총 대화 횟수: 4회
    ============================================================
"""

import logging
import sys
from src.conversation_manager import ConversationManager

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('conversation.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """메인 함수 - 대화 루프 실행"""
    # 환영 메시지 출력
    print("=" * 60)
    print("AI 어시스턴트에 오신 것을 환영합니다!")
    print("'quit', 'exit', 또는 '종료'를 입력하면 대화를 종료할 수 있습니다.")
    print("=" * 60)
    print()
    
    try:
        # ConversationManager 초기화
        # 기본 시스템 메시지 설정: "당신은 도움이 되는 AI 어시스턴트입니다."
        system_message = "당신은 도움이 되는 AI 어시스턴트입니다."
        conversation_manager = ConversationManager(system_message=system_message)
        logger.info("ConversationManager 초기화 완료")
        
        # 무한 대화 루프
        while True:
            try:
                # 사용자 입력 받기
                user_input = input("사용자: ").strip()
                
                # 종료 명령어 확인 ('quit', 'exit', '종료')
                if user_input.lower() in ['quit', 'exit', '종료']:
                    logger.info("사용자가 종료 명령어를 입력했습니다.")
                    break
                
                # 빈 입력은 무시
                if not user_input:
                    print("메시지를 입력해주세요.")
                    continue
                
                # ConversationManager.chat() 호출하여 AI 응답 받기
                ai_response = conversation_manager.chat(user_input)
                
                # AI 응답 출력
                print(f"AI: {ai_response}")
                print()  # 가독성을 위한 빈 줄
                
            except KeyboardInterrupt:
                # Ctrl+C 입력 시 루프 종료
                logger.info("사용자가 Ctrl+C를 눌렀습니다.")
                print("\n")  # 줄바꿈
                break
                
            except ValueError as e:
                # 입력 검증 오류 처리
                logger.warning(f"입력 검증 오류: {str(e)}")
                print(f"입력 오류: {str(e)}")
                print()
                
            except Exception as e:
                # 일반 예외 처리
                logger.error(f"오류 발생: {str(e)}", exc_info=True)
                print(f"오류가 발생했습니다: {str(e)}")
                print("계속하려면 Enter를 누르세요...")
                try:
                    input()
                except KeyboardInterrupt:
                    break
                print()
    
    except KeyboardInterrupt:
        # 프로그램 시작 시 Ctrl+C 입력 처리
        logger.info("프로그램이 중단되었습니다.")
        print("\n")
    
    except Exception as e:
        # 초기화 오류 처리
        logger.error(f"초기화 오류: {str(e)}", exc_info=True)
        print(f"프로그램 초기화 중 오류가 발생했습니다: {str(e)}")
        sys.exit(1)
    
    finally:
        # 깔끔한 종료 메시지 출력
        try:
            message_count = conversation_manager.get_message_count()
            print("=" * 60)
            print("대화를 종료합니다. 안녕히 가세요!")
            print(f"총 대화 횟수: {message_count}회")
            print("=" * 60)
            logger.info(f"프로그램 종료. 총 대화 횟수: {message_count}회")
        except NameError:
            # conversation_manager가 초기화되지 않은 경우
            print("=" * 60)
            print("대화를 종료합니다. 안녕히 가세요!")
            print("=" * 60)


if __name__ == "__main__":
    main()
