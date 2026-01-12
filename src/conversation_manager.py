"""
대화 관리 모듈
"""

import logging
from typing import List, Dict, Optional, Literal
from openai import OpenAI
from openai import APIError, APIConnectionError, RateLimitError
from dotenv import load_dotenv
import os

# 환경변수 로드 (.env)
load_dotenv()

# 로거 설정
logger = logging.getLogger(__name__)

# 메시지 역할 타입 정의
MessageRole = Literal["system", "user", "assistant"]
MessageDict = Dict[Literal["role", "content"], str]


class ConversationManager:
    """대화 세션을 관리하는 클래스
    
    OpenAI API를 사용하여 대화를 관리하고 히스토리를 저장합니다.
    대화 횟수를 추적하고 로깅 기능을 제공합니다.
    
    Attributes:
        client: OpenAI API 클라이언트 인스턴스
        messages: 대화 히스토리 리스트
        message_count: 대화 메시지 횟수 (사용자 입력 + AI 응답)
    """
    
    def __init__(self, system_message: Optional[str] = None):
        """ConversationManager 초기화
        
        Args:
            system_message: 시스템 메시지 (선택적). 
                          제공되면 대화 시작 시 시스템 역할로 추가됩니다.
        
        Raises:
            ValueError: OPENAI_API_KEY 환경변수가 설정되지 않은 경우
        """
        # OpenAI API 클라이언트 초기화
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            error_msg = "OPENAI_API_KEY 환경변수가 설정되지 않았습니다. .env 파일을 확인해주세요."
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        self.client = OpenAI(api_key=api_key)
        
        # 대화 히스토리를 저장할 messages 리스트
        self.messages: List[MessageDict] = []
        
        # 대화 횟수 카운터 초기화
        self.message_count: int = 0
        
        # 시스템 메시지가 제공된 경우 추가
        if system_message:
            self.messages.append({
                "role": "system",
                "content": system_message
            })
            logger.info(f"시스템 메시지 설정: {system_message[:50]}...")
    
    def chat(self, user_input: str) -> str:
        """사용자 입력을 받아 AI 응답을 반환합니다.
        
        Args:
            user_input: 사용자의 입력 메시지
            
        Returns:
            AI의 응답 메시지
            
        Raises:
            ValueError: 사용자 입력이 비어있는 경우
            RateLimitError: API 요청 한도 초과 시
            APIConnectionError: 네트워크 연결 문제 시
            APIError: OpenAI API 호출 실패 시
            Exception: 예상치 못한 오류 발생 시
        """
        # 1단계: 입력 검증
        if not user_input or not user_input.strip():
            error_msg = "사용자 입력이 비어있습니다. 메시지를 입력해주세요."
            logger.warning(error_msg)
            raise ValueError(error_msg)
        
        # 2단계: 사용자 입력을 messages 리스트에 추가
        # 대화 히스토리에 사용자 메시지를 추가하여 컨텍스트 유지
        user_message = user_input.strip()
        self.messages.append({
            "role": "user",
            "content": user_message
        })
        self.message_count += 1
        logger.info(f"사용자 메시지 추가 (총 {self.message_count}개): {user_message[:50]}...")
        
        try:
            # 3단계: OpenAI API 호출하여 응답 생성
            # - 모델: gpt-4o-mini (경제적이고 빠른 모델)
            # - temperature: 0.7 (창의성과 일관성의 균형)
            # - 전체 messages 히스토리 전달 (대화 맥락 유지)
            logger.debug(f"OpenAI API 호출 시작 (메시지 수: {len(self.messages)})")
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=self.messages,
                temperature=0.7
            )
            
            # 4단계: AI 응답 추출
            # API 응답에서 첫 번째 선택지의 메시지 내용을 가져옴
            assistant_message = response.choices[0].message.content
            
            if not assistant_message:
                raise APIError("AI 응답이 비어있습니다.")
            
            # 5단계: AI 응답을 messages 리스트에 추가
            # 대화 히스토리에 AI 응답을 추가하여 다음 대화에서 참조 가능하도록 함
            self.messages.append({
                "role": "assistant",
                "content": assistant_message
            })
            self.message_count += 1
            logger.info(f"AI 응답 추가 (총 {self.message_count}개): {assistant_message[:50]}...")
            
            # 6단계: AI 응답 텍스트 반환
            return assistant_message
            
        except RateLimitError as e:
            # API 요청 한도 초과 에러 처리
            error_msg = "API 요청 한도가 초과되었습니다. 잠시 후 다시 시도해주세요."
            logger.error(f"{error_msg} 원본 오류: {str(e)}")
            raise RateLimitError(error_msg) from e
            
        except APIConnectionError as e:
            # 네트워크 연결 문제 에러 처리
            error_msg = "네트워크 연결에 문제가 있습니다. 인터넷 연결을 확인해주세요."
            logger.error(f"{error_msg} 원본 오류: {str(e)}")
            raise APIConnectionError(error_msg) from e
            
        except APIError as e:
            # 기타 API 에러 처리
            error_msg = f"OpenAI API 호출 중 오류가 발생했습니다: {str(e)}"
            logger.error(error_msg)
            raise APIError(error_msg) from e
            
        except Exception as e:
            # 예상치 못한 에러 처리
            error_msg = f"예상치 못한 오류가 발생했습니다: {str(e)}"
            logger.error(error_msg, exc_info=True)
            raise Exception(error_msg) from e
    
    def get_messages(self) -> List[MessageDict]:
        """대화 히스토리를 반환합니다.
        
        Returns:
            대화 히스토리 리스트의 복사본. 
            각 항목은 {"role": str, "content": str} 형식입니다.
        """
        return self.messages.copy()
    
    def get_message_count(self) -> int:
        """대화 메시지 횟수를 반환합니다.
        
        Returns:
            현재까지의 대화 메시지 횟수 (사용자 입력 + AI 응답)
        """
        return self.message_count
    
    def clear_history(self) -> None:
        """대화 히스토리를 초기화합니다.
        
        시스템 메시지는 유지하고, 사용자와 AI의 대화만 삭제합니다.
        """
        system_messages = [msg for msg in self.messages if msg["role"] == "system"]
        self.messages = system_messages
        self.message_count = 0
        logger.info("대화 히스토리가 초기화되었습니다.")
