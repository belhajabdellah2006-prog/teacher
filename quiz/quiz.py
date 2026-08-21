# quiz.py - Complete file with thread-safe GUI updates, 8-case psychological analysis,
#           and language switcher (English/Korean). No database saving. All text in English.
import sys
import os
import asyncio
import websockets
import json
import random
import string
import ssl
import time
from threading import Thread
import threading
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
import websockets.exceptions
from collections import deque
import secrets
import logging
import html
from urllib.parse import urlparse
import re
import base64
import csv
from datetime import datetime
import math
import io

# Add parent directory to path to import token_manager
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from token_manager import get_current_room, get_token, is_authenticated, sync_if_needed

# Enhanced Security Configuration
EXAM_SEND_LIMIT = 10
RESULT_REQUEST_LIMIT = 5
RATE_WINDOW = 60
EXAM_WINDOW = 300
MAX_MESSAGE_SIZE = 10 * 1024 * 1024
MAX_QUESTIONS_PER_EXAM = 30
MAX_QUESTION_LENGTH = 1000
MAX_OPTION_LENGTH = 200
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']
MAX_RECONNECT_ATTEMPTS = 3
port = 5002
DEBUG = False

# Image security constants
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_IMAGE_MIME_TYPES = {'image/png', 'image/jpeg', 'image/gif', 'image/bmp', 'image/webp'}
ALLOWED_IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'}
IMAGE_MAGIC_BYTES = {
    b'\x89PNG\r\n\x1a\n': 'png',
    b'\xff\xd8\xff': 'jpeg',
    b'GIF87a': 'gif',
    b'GIF89a': 'gif',
    b'BM': 'bmp',
    b'RIFF': 'webp',
}

# ========== TRANSLATIONS ==========
TRANSLATIONS = {
    'en': {
        # Main window
        'window_title': 'Exam Manager • Room {room}',
        'status_connecting': 'Connecting to server...',
        'status_connected': 'Connected to server successfully',
        'status_connection_lost': 'Connection lost - attempting reconnect...',
        'status_connection_error': 'Connection error',
        'status_students_online': 'Connected - {count} students online',
        'no_questions_label': 'No questions added yet. Click \'Add Question\' to start building your quiz.',
        'preview_duration': '<b>Questions:</b> {count}',
        'quiz_preview_group': 'Quiz Preview',
        'add_question_tooltip': 'Add Question',
        'clear_questions_tooltip': 'Clear All Questions',
        'analytics_tooltip': 'Analytics Dashboard',
        'start_exam_tooltip': 'Start Exam',
        'ai_tooltip': 'AI Generate Quiz (Coming Soon)',
        'language_toggle': 'EN',
        'back_to_preview': '← Back to Quiz Preview',
        # QuestionDialog
        'add_question_title': 'Add New Question',
        'question_label': 'Question:',
        'points_label': 'Points:',
        'answer_type_label': 'Answer Type:',
        'image_label': 'Image:',
        'add_image_btn': '📎 Add Image',
        'no_image_selected': 'No image selected',
        'options_group': 'Multiple Choice Options',
        'add_option_btn': '+ Add Option',
        'text_answer_group': 'Text Answer',
        'correct_answer_label': 'Correct Answer:',
        'save_question_btn': 'Save Question',
        'cancel_btn': 'Cancel',
        'placeholder_question': 'Enter the question text here...',
        'placeholder_option': 'Option text...',
        'placeholder_correct_answer': 'Enter the correct text answer...',
        # Messages
        'msg_invalid_image': 'Invalid Image',
        'msg_image_rejected': 'Image rejected: {error}',
        'msg_error_reading_image': 'Failed to read image: {error}',
        'msg_coming_soon': 'Coming Soon',
        'msg_text_answer_coming_soon': 'Text answer questions are coming soon! Please use Multiple Choice for now.',
        'msg_question_too_short': 'Question text is too short (minimum 5 characters)',
        'msg_at_least_2_options': 'Multiple choice questions must have at least 2 options',
        'msg_at_least_one_correct': 'Multiple choice questions must have at least one correct answer',
        'msg_correct_answer_empty': 'Correct text answer cannot be empty',
        'msg_limit_reached': 'Maximum {max} questions allowed per exam',
        'msg_invalid_question_format': 'Invalid question format',
        'msg_validation_error': 'Validation Error',
        'msg_error_adding_question': 'Failed to add question',
        'msg_clear_all': 'Clear All Questions',
        'msg_clear_confirm': 'Are you sure you want to remove all questions?',
        'msg_questions_cleared': 'Questions Cleared',
        'msg_all_questions_removed': 'All questions removed',
        'msg_no_questions': 'Please add questions first',
        'msg_connection_error': 'Cannot send exam - connection is not secure',
        'msg_too_many_questions': 'Too Many Questions',
        'msg_exam_too_large': 'Exam data is too large. Please reduce content or images.',
        'msg_failed_to_send': 'Failed to send exam',
        # ExamSettingsWindow
        'exam_settings_title': 'Exam Configuration',
        'exam_settings_subtitle': '⚙️ Exam Configuration',
        'difficulty_group': '📊 Difficulty Level',
        'difficulty_value': '{value}',
        'difficulty_easy': 'Easy (1)',
        'difficulty_medium': 'Medium (3)',
        'difficulty_hard': 'Hard (5)',
        'difficulty_desc_1': '📗 Very easy - suitable for beginners or review sessions',
        'difficulty_desc_2': '📘 Easy - good for building confidence',
        'difficulty_desc_3': '📘 Balanced - suitable for most students',
        'difficulty_desc_4': '📙 Hard - challenges students appropriately',
        'difficulty_desc_5': '📕 Very hard - advanced level, for expert students',
        'duration_group': '⏱️ Time Settings',
        'duration_short': '10 sec',
        'duration_medium': '30 min',
        'duration_long': '1 hour',
        'duration_desc_short': '⚡ {seconds} seconds - Very short, quick quiz',
        'duration_desc_min': '⏱️ {minutes} minutes - Short assessment',
        'duration_desc_short_exam': '📝 {minutes} minutes - Standard short exam',
        'duration_desc_moderate': '📚 {minutes} minutes - Moderate length exam',
        'duration_desc_comprehensive': '📖 {minutes} minutes - Comprehensive exam',
        'duration_desc_extended': '🎓 {minutes} minutes - Extended exam session',
        'duration_desc_full': '🏆 1 hour - Full length examination',
        'start_exam_btn': '🚀 Start Exam',
        'cancel_exam_btn': '✕ Cancel',
        # AnalyticsWidget
        'analytics_title': 'Analytics Dashboard',
        'tab_overview': '📊 Overview',
        'tab_psych': '🧠 Psychological Analysis',
        'refresh_btn': '🔄 Refresh',
        'metric_total_students': 'Total Students',
        'metric_avg_score': 'Average Score',
        'metric_completion': 'Completion Rate',
        'metric_avg_difficulty': 'Avg Difficulty',
        'table_header_student': 'Student',
        'table_header_score': 'Score %',
        'table_header_difficulty': 'Difficulty',
        'table_header_case': 'Case',
        'table_header_analyse': 'Analyse',
        'analyse_btn': '🔍 Analyse',
        'difficulty_explanation_title': '📊 Difficulty Level Analysis',
        'difficulty_explanation_text': 'This analysis compares the difficulty level you set for the exam with the average difficulty reported by your students.',
        'difficulty_harder': '🔴 <b>The exam is HARDER for students than you predicted.</b><br>Students found it {diff:.2f} points more difficult.',
        'difficulty_easier': '🟢 <b>The exam is EASIER for students than you predicted.</b><br>Students found it {-diff:.2f} points easier.',
        'difficulty_match': '🟡 <b>The difficulty level matches what students experienced.</b><br>Difference: {absdiff:.2f} points.',
        'difficulty_stats': '<b>📈 Statistics:</b><br>• Your expected difficulty: {teacher:.1f}/5<br>• Students\' average difficulty: {student:.1f}/5',
        'difficulty_no_data': '⏳ Waiting for student submissions or difficulty data.',
        # StudentAnalysisDialog
        'analysis_title': '📊 Psychological Analysis - {name}',
        'analysis_header': '🧠 Psychological Analysis for <b>{name}</b>',
        'analysis_score': '<b>Score:</b> {score:.1f}%',
        'analysis_difficulty': '<b>Difficulty:</b> {difficulty}/5',
        'analysis_case': '<b>Case:</b> {symbol} {case}',
        'analysis_group': '📝 Analysis',
        'profile_group': '🧬 Psychological Profile',
        'rec_group': '💡 Recommendations',
        'analysis_accuracy': '<b>Accuracy:</b> {acc:.0f}%',
        'analysis_risk': '<b>Risk Level:</b> {risk}',
        'close_btn': 'Close',
        # ResultsWindow
        'results_title': 'Exam Results - Detailed View',
        'results_stats_total': 'Total Students',
        'results_stats_avg': 'Average Score',
        'results_stats_completion': 'Completion Rate',
        'results_stats_avg_diff': 'Avg Difficulty',
        'results_stats_high': 'Highest Score',
        'results_stats_low': 'Lowest Score',
        'results_table_headers': ['Student Name', 'Score', 'Percentage', 'Time Taken', 'Difficulty Rating', 'Status', 'Case', 'Submission Time'],
        'results_status_completed': 'Completed',
        'results_status_inprogress': 'In Progress',
        # Notification messages
        'notif_connection': 'Connection',
        'notif_connected': 'Connected to server successfully',
        'notif_connection_lost': 'Attempting to reconnect...',
        'notif_error': 'Error',
        'notif_websocket_error': 'WebSocket connection error',
        'notif_new_submission': 'New Submission',
        'notif_submission_detail': '{name} submitted (Difficulty: {difficulty})',
        'notif_results_updated': 'Results Updated',
        'notif_exam_ended': 'Exam Ended',
        'notif_exam_started': 'Exam Started',
        'notif_exam_sent': 'Exam sent to students',
        'notif_question_added': 'Question Added',
        'notif_new_question_added': 'New question added to exam',
        'notif_questions_cleared': 'Questions Cleared',
        'notif_all_questions_removed': 'All questions removed',
        'notif_request_sent': 'Request Sent',
        'notif_requested_latest': 'Requested latest results from server',
        # Analysis cases (psychological)
        'case_1_name': 'Confident Achiever',
        'case_1_analysis': 'Excellent student with high confidence and competence. May underestimate future challenges.',
        'case_1_profile': 'High confidence, academic intelligence, may tend to slight arrogance',
        'case_1_rec': 'Provide advanced materials, warn against arrogance, encourage helping others',
        'case_2_name': 'Ideal Balanced',
        'case_2_analysis': 'Student with perfect balance between performance and self-assessment. High metacognitive awareness.',
        'case_2_profile': 'Psychologically mature, aware, balanced, high self-assessment ability',
        'case_2_rec': 'Continue same approach, encourage innovation, role model for others',
        'case_3_name': 'Hardworking Genius',
        'case_3_analysis': 'Genius student who excels despite difficulties. High psychological flexibility and adaptability.',
        'case_3_profile': 'Exceptional intelligence, high flexibility, persistence, loves challenges',
        'case_3_rec': 'Advanced enrichment programs, competition participation, guidance towards excellence',
        'case_4_name': 'Underutilized Potential',
        'case_4_analysis': 'Student with potential but underutilized. Average performance despite easy exam indicates lack of motivation or focus.',
        'case_4_profile': 'High potential underutilized, may suffer from attention deficit or low motivation',
        'case_4_rec': 'Motivation, goal setting, diversify learning methods, monitor focus',
        'case_5_name': 'Normal Student',
        'case_5_analysis': 'Student on the normal track. Performance and assessment are aligned. Needs continuous encouragement to develop.',
        'case_5_profile': 'Normal, balanced, needs motivation to reach next level',
        'case_5_rec': 'Continuous encouragement, gradual goal setting, diversify educational activities',
        'case_6_name': 'Hardworking Needing Support',
        'case_6_analysis': 'Student who makes clear effort but needs academic support. Aware of difficulty - positive indicator.',
        'case_6_profile': 'Hardworking, aware of difficulties, needs confidence building and academic support',
        'case_6_rec': 'Intensive academic support, confidence building, study groups, review basics',
        'case_7_name': 'Lost in Illusion',
        'case_7_analysis': 'Dangerous situation! Student suffers from severe weakness with no reality awareness. Needs immediate intervention.',
        'case_7_profile': 'Severe weakness in self-assessment, lack of metacognitive awareness, needs academic rescue',
        'case_7_rec': '⚠️ Immediate intervention! Comprehensive diagnosis, intensive remedial plan, review basics from scratch',
        'case_8_name': 'Needs Rescue',
        'case_8_analysis': 'Student clearly suffers and is aware of their difficulty. Needs intensive psychological and academic support.',
        'case_8_profile': 'Suffering academically and psychologically, aware of problem (positive point), needs comprehensive support',
        'case_8_rec': 'Psychological support first, then academic, extra time, customized education, continuous monitoring',
        'case_unknown': 'Undefined Case',
        'case_unknown_analysis': 'Case not recognized.',
        'case_unknown_profile': 'Not available',
        'case_unknown_rec': 'Please verify inputs',
    },
    'ko': {
        # Main window
        'window_title': '시험 관리자 • 방 {room}',
        'status_connecting': '서버에 연결 중...',
        'status_connected': '서버에 성공적으로 연결됨',
        'status_connection_lost': '연결 끊김 - 재연결 시도 중...',
        'status_connection_error': '연결 오류',
        'status_students_online': '연결됨 - {count}명의 학생 온라인',
        'no_questions_label': '아직 추가된 질문이 없습니다. \'질문 추가\'를 클릭하여 퀴즈를 만드세요.',
        'preview_duration': '<b>질문:</b> {count}',
        'quiz_preview_group': '퀴즈 미리보기',
        'add_question_tooltip': '질문 추가',
        'clear_questions_tooltip': '모든 질문 지우기',
        'analytics_tooltip': '분석 대시보드',
        'start_exam_tooltip': '시험 시작',
        'ai_tooltip': 'AI 퀴즈 생성 (곧 제공)',
        'language_toggle': '한국어',
        'back_to_preview': '← 퀴즈 미리보기로 돌아가기',
        # QuestionDialog
        'add_question_title': '새 질문 추가',
        'question_label': '질문:',
        'points_label': '점수:',
        'answer_type_label': '답변 유형:',
        'image_label': '이미지:',
        'add_image_btn': '📎 이미지 추가',
        'no_image_selected': '선택된 이미지 없음',
        'options_group': '객관식 옵션',
        'add_option_btn': '+ 옵션 추가',
        'text_answer_group': '텍스트 답변',
        'correct_answer_label': '정답:',
        'save_question_btn': '질문 저장',
        'cancel_btn': '취소',
        'placeholder_question': '질문 텍스트를 입력하세요...',
        'placeholder_option': '옵션 텍스트...',
        'placeholder_correct_answer': '올바른 텍스트 답변을 입력하세요...',
        # Messages
        'msg_invalid_image': '잘못된 이미지',
        'msg_image_rejected': '이미지 거부됨: {error}',
        'msg_error_reading_image': '이미지 읽기 실패: {error}',
        'msg_coming_soon': '곧 제공',
        'msg_text_answer_coming_soon': '텍스트 답변 질문은 곧 제공됩니다! 지금은 객관식을 사용하세요.',
        'msg_question_too_short': '질문 텍스트가 너무 짧습니다 (최소 5자)',
        'msg_at_least_2_options': '객관식 질문에는 최소 2개의 옵션이 필요합니다',
        'msg_at_least_one_correct': '객관식 질문에는 최소 하나의 정답이 필요합니다',
        'msg_correct_answer_empty': '정답 텍스트는 비워둘 수 없습니다',
        'msg_limit_reached': '시험당 최대 {max}개의 질문만 허용됩니다',
        'msg_invalid_question_format': '잘못된 질문 형식',
        'msg_validation_error': '유효성 검사 오류',
        'msg_error_adding_question': '질문 추가 실패',
        'msg_clear_all': '모든 질문 지우기',
        'msg_clear_confirm': '모든 질문을 제거하시겠습니까?',
        'msg_questions_cleared': '질문 삭제됨',
        'msg_all_questions_removed': '모든 질문이 제거되었습니다',
        'msg_no_questions': '먼저 질문을 추가해주세요',
        'msg_connection_error': '시험을 보낼 수 없습니다 - 연결이 안전하지 않습니다',
        'msg_too_many_questions': '질문이 너무 많음',
        'msg_exam_too_large': '시험 데이터가 너무 큽니다. 콘텐츠나 이미지를 줄여주세요.',
        'msg_failed_to_send': '시험 보내기 실패',
        # ExamSettingsWindow
        'exam_settings_title': '시험 설정',
        'exam_settings_subtitle': '⚙️ 시험 설정',
        'difficulty_group': '📊 난이도 수준',
        'difficulty_value': '{value}',
        'difficulty_easy': '쉬움 (1)',
        'difficulty_medium': '보통 (3)',
        'difficulty_hard': '어려움 (5)',
        'difficulty_desc_1': '📗 매우 쉬움 - 초보자나 복습 세션에 적합',
        'difficulty_desc_2': '📘 쉬움 - 자신감 향상에 좋음',
        'difficulty_desc_3': '📘 균형 잡힘 - 대부분의 학생에게 적합',
        'difficulty_desc_4': '📙 어려움 - 학생들에게 적절한 도전',
        'difficulty_desc_5': '📕 매우 어려움 - 고급 수준, 전문 학생용',
        'duration_group': '⏱️ 시간 설정',
        'duration_short': '10초',
        'duration_medium': '30분',
        'duration_long': '1시간',
        'duration_desc_short': '⚡ {seconds}초 - 매우 짧은 퀴즈',
        'duration_desc_min': '⏱️ {minutes}분 - 짧은 평가',
        'duration_desc_short_exam': '📝 {minutes}분 - 표준 짧은 시험',
        'duration_desc_moderate': '📚 {minutes}분 - 중간 길이 시험',
        'duration_desc_comprehensive': '📖 {minutes}분 - 종합 시험',
        'duration_desc_extended': '🎓 {minutes}분 - 확장 시험 세션',
        'duration_desc_full': '🏆 1시간 - 전체 길이 시험',
        'start_exam_btn': '🚀 시험 시작',
        'cancel_exam_btn': '✕ 취소',
        # AnalyticsWidget
        'analytics_title': '분석 대시보드',
        'tab_overview': '📊 개요',
        'tab_psych': '🧠 심리 분석',
        'refresh_btn': '🔄 새로고침',
        'metric_total_students': '총 학생 수',
        'metric_avg_score': '평균 점수',
        'metric_completion': '완료율',
        'metric_avg_difficulty': '평균 난이도',
        'table_header_student': '학생',
        'table_header_score': '점수 %',
        'table_header_difficulty': '난이도',
        'table_header_case': '사례',
        'table_header_analyse': '분석',
        'analyse_btn': '🔍 분석',
        'difficulty_explanation_title': '📊 난이도 수준 분석',
        'difficulty_explanation_text': '이 분석은 시험에 설정한 난이도와 학생들이 보고한 평균 난이도를 비교합니다.',
        'difficulty_harder': '🔴 <b>시험이 예상보다 학생들에게 더 어렵습니다.</b><br>학생들이 {diff:.2f}점 더 어렵다고 느꼈습니다.',
        'difficulty_easier': '🟢 <b>시험이 예상보다 학생들에게 더 쉽습니다.</b><br>학생들이 {-diff:.2f}점 더 쉽다고 느꼈습니다.',
        'difficulty_match': '🟡 <b>난이도가 학생들이 경험한 것과 일치합니다.</b><br>차이: {absdiff:.2f}점.',
        'difficulty_stats': '<b>📈 통계:</b><br>• 예상 난이도: {teacher:.1f}/5<br>• 학생 평균 난이도: {student:.1f}/5',
        'difficulty_no_data': '⏳ 학생 제출 또는 난이도 데이터를 기다리는 중입니다.',
        # StudentAnalysisDialog
        'analysis_title': '📊 심리 분석 - {name}',
        'analysis_header': '🧠 <b>{name}</b>에 대한 심리 분석',
        'analysis_score': '<b>점수:</b> {score:.1f}%',
        'analysis_difficulty': '<b>난이도:</b> {difficulty}/5',
        'analysis_case': '<b>사례:</b> {symbol} {case}',
        'analysis_group': '📝 분석',
        'profile_group': '🧬 심리 프로필',
        'rec_group': '💡 추천 사항',
        'analysis_accuracy': '<b>정확도:</b> {acc:.0f}%',
        'analysis_risk': '<b>위험 수준:</b> {risk}',
        'close_btn': '닫기',
        # ResultsWindow
        'results_title': '시험 결과 - 상세 보기',
        'results_stats_total': '총 학생 수',
        'results_stats_avg': '평균 점수',
        'results_stats_completion': '완료율',
        'results_stats_avg_diff': '평균 난이도',
        'results_stats_high': '최고 점수',
        'results_stats_low': '최저 점수',
        'results_table_headers': ['학생 이름', '점수', '백분율', '소요 시간', '난이도', '상태', '사례', '제출 시간'],
        'results_status_completed': '완료',
        'results_status_inprogress': '진행 중',
        # Notification messages
        'notif_connection': '연결',
        'notif_connected': '서버에 성공적으로 연결됨',
        'notif_connection_lost': '재연결 시도 중...',
        'notif_error': '오류',
        'notif_websocket_error': 'WebSocket 연결 오류',
        'notif_new_submission': '새 제출',
        'notif_submission_detail': '{name} 제출됨 (난이도: {difficulty})',
        'notif_results_updated': '결과 업데이트됨',
        'notif_exam_ended': '시험 종료됨',
        'notif_exam_started': '시험 시작됨',
        'notif_exam_sent': '시험이 학생들에게 전송됨',
        'notif_question_added': '질문 추가됨',
        'notif_new_question_added': '새 질문이 시험에 추가됨',
        'notif_questions_cleared': '질문 삭제됨',
        'notif_all_questions_removed': '모든 질문이 제거됨',
        'notif_request_sent': '요청 전송됨',
        'notif_requested_latest': '서버에서 최신 결과를 요청함',
        # Analysis cases (psychological) - Korean
        'case_1_name': '자신감 있는 성취자',
        'case_1_analysis': '높은 자신감과 능력을 가진 우수한 학생. 미래의 도전을 과소평가할 수 있음.',
        'case_1_profile': '높은 자신감, 학문적 지능, 약간의 오만함 경향',
        'case_1_rec': '고급 자료 제공, 오만함에 대한 경고, 다른 사람 돕기 장려',
        'case_2_name': '이상적 균형형',
        'case_2_analysis': '성과와 자기 평가 사이에 완벽한 균형을 가진 학생. 높은 메타인지 인식.',
        'case_2_profile': '심리적으로 성숙함, 인식함, 균형 잡힘, 높은 자기 평가 능력',
        'case_2_rec': '현재 접근 방식 유지, 혁신 장려, 타인의 역할 모델',
        'case_3_name': '열심히 하는 천재',
        'case_3_analysis': '어려움에도 불구하고 뛰어난 천재 학생. 높은 심리적 유연성과 적응력.',
        'case_3_profile': '탁월한 지능, 높은 유연성, 끈기, 도전을 좋아함',
        'case_3_rec': '고급 강화 프로그램, 대회 참여, 우수성 지도',
        'case_4_name': '활용되지 않은 잠재력',
        'case_4_analysis': '잠재력이 있지만 활용되지 않은 학생. 쉬운 시험에도 평균 성과는 동기 부여나 집중력 부족을 나타냄.',
        'case_4_profile': '높은 잠재력이 활용되지 않음, 주의력 결핍이나 낮은 동기 부여로 고통받을 수 있음',
        'case_4_rec': '동기 부여, 목표 설정, 학습 방법 다양화, 집중력 모니터링',
        'case_5_name': '보통 학생',
        'case_5_analysis': '정상적인 궤도의 학생. 성과와 평가가 일치함. 발전을 위해 지속적인 격려 필요.',
        'case_5_profile': '정상적, 균형 잡힘, 다음 수준으로 도달하기 위해 동기 부여 필요',
        'case_5_rec': '지속적 격려, 점진적 목표 설정, 교육 활동 다양화',
        'case_6_name': '도움이 필요한 노력형',
        'case_6_analysis': '명확한 노력을 하지만 학업 지원이 필요한 학생. 어려움을 인식함 - 긍정적 지표.',
        'case_6_profile': '열심히 일함, 어려움 인식, 자신감 구축 및 학업 지원 필요',
        'case_6_rec': '집중 학업 지원, 자신감 구축, 스터디 그룹, 기초 복습',
        'case_7_name': '환상에 빠진 자',
        'case_7_analysis': '위험한 상황! 학생은 현실 인식 없이 심각한 약점으로 고통받음. 즉각적인 개입 필요.',
        'case_7_profile': '자기 평가의 심각한 약점, 메타인지 인식 부족, 학적 구조 필요',
        'case_7_rec': '⚠️ 즉각적인 개입! 포괄적 진단, 집중 교정 계획, 기초부터 다시 복습',
        'case_8_name': '구조 필요',
        'case_8_analysis': '학생이 명확히 고통받고 자신의 어려움을 인식함. 집중적인 심리 및 학업 지원 필요.',
        'case_8_profile': '학업 및 심리적으로 고통받음, 문제 인식(긍정적 요소), 포괄적 지원 필요',
        'case_8_rec': '심리적 지원 먼저, 그 다음 학업, 추가 시간, 맞춤형 교육, 지속적 모니터링',
        'case_unknown': '정의되지 않은 사례',
        'case_unknown_analysis': '사례를 인식할 수 없음.',
        'case_unknown_profile': '사용할 수 없음',
        'case_unknown_rec': '입력을 확인하세요',
    }
}

# ========== GET TOKEN AND ROOM FROM TOKEN_MANAGER ==========
ROOM_ID = get_current_room()
TOKEN = get_token()

if not TOKEN or not ROOM_ID:
    print("❌ ERROR: No valid token or room found in token_manager!")
    print("Please log in first before launching the quiz module.")
else:
    print(f" Quiz module loaded with Room: {ROOM_ID}, Token: {TOKEN[:20]}...")

# Import PySide6 with error handling
try:
    from PySide6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QTextEdit, QComboBox, QSpinBox, QPushButton, QLineEdit,
        QCheckBox, QLabel, QMessageBox, QListWidget, QDialog,
        QDialogButtonBox, QFormLayout, QGroupBox, QScrollArea, QFileDialog,
        QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView,
        QStatusBar, QSystemTrayIcon, QMenu, QSlider, QFrame, QGraphicsOpacityEffect,
        QStackedWidget, QProgressBar, QProgressDialog
    )
    from PySide6.QtCore import Qt, Signal, QTimer, QPropertyAnimation, QEasingCurve, QPointF, QRect, QPoint, QSize, QByteArray, QThread
    from PySide6.QtGui import QFont, QIcon, QPixmap, QColor, QAction, QPainter
    from PySide6.QtSvg import QSvgRenderer
except ImportError as e:
    print(f"❌ PySide6 import error: {e}")
    print("Please ensure PySide6 is installed: pip install PySide6")
    sys.exit(1)

#import matplotlib.pyplot as plt
#from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
#from matplotlib.figure import Figure
import numpy as np
from PIL import Image, ImageOps
import io

# ========== SVG ICONS (UPDATED TO BLUE) ==========
PEN_SVG = '''<svg width="800px" height="800px" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M21.1938 2.80624C22.2687 3.88124 22.2687 5.62415 21.1938 6.69914L20.6982 7.19469C20.5539 7.16345 20.3722 7.11589 20.1651 7.04404C19.6108 6.85172 18.8823 6.48827 18.197 5.803C17.5117 5.11774 17.1483 4.38923 16.956 3.8349C16.8841 3.62781 16.8366 3.44609 16.8053 3.30179L17.3009 2.80624C18.3759 1.73125 20.1188 1.73125 21.1938 2.80624Z" fill="#4299E1"/>
<path d="M14.5801 13.3128C14.1761 13.7168 13.9741 13.9188 13.7513 14.0926C13.4886 14.2975 13.2043 14.4732 12.9035 14.6166C12.6485 14.7381 12.3775 14.8284 11.8354 15.0091L8.97709 15.9619C8.71035 16.0508 8.41626 15.9814 8.21744 15.7826C8.01862 15.5837 7.9492 15.2897 8.03811 15.0229L8.99089 12.1646C9.17157 11.6225 9.26191 11.3515 9.38344 11.0965C9.52679 10.7957 9.70249 10.5114 9.90743 10.2487C10.0812 10.0259 10.2832 9.82394 10.6872 9.41993L15.6033 4.50385C15.867 5.19804 16.3293 6.05663 17.1363 6.86366C17.9434 7.67069 18.802 8.13296 19.4962 8.39674L14.5801 13.3128Z" fill="#4299E1"/>
<path d="M20.5355 20.5355C22 19.0711 22 16.714 22 12C22 10.4517 22 9.15774 21.9481 8.0661L15.586 14.4283C15.2347 14.7797 14.9708 15.0437 14.6738 15.2753C14.3252 15.5473 13.948 15.7804 13.5488 15.9706C13.2088 16.1327 12.8546 16.2506 12.3833 16.4076L9.45143 17.3849C8.64568 17.6535 7.75734 17.4438 7.15678 16.8432C6.55621 16.2427 6.34651 15.3543 6.61509 14.5486L7.59235 11.6167C7.74936 11.1454 7.86732 10.7912 8.02935 10.4512C8.21958 10.052 8.45272 9.6748 8.72466 9.32615C8.9563 9.02918 9.22032 8.76528 9.57173 8.41404L15.9339 2.05188C14.8423 2 13.5483 2 12 2C7.28595 2 4.92893 2 3.46447 3.46447C2 4.92893 2 7.28595 2 12C2 16.714 2 19.0711 3.46447 20.5355C4.92893 22 7.28595 22 12 22C16.714 22 19.0711 22 20.5355 20.5355Z" fill="#4299E1"/>
</svg>'''

TRASH_SVG = '''<svg width="800px" height="800px" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M4 6H20L18.4199 20.2209C18.3074 21.2337 17.4512 22 16.4321 22H7.56786C6.54876 22 5.69264 21.2337 5.5801 20.2209L4 6Z" stroke="#4299E1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M7.34491 3.14716C7.67506 2.44685 8.37973 2 9.15396 2H14.846C15.6203 2 16.3249 2.44685 16.6551 3.14716L18 6H6L7.34491 3.14716Z" stroke="#4299E1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M2 6H22" stroke="#4299E1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M10 11V16" stroke="#4299E1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M14 11V16" stroke="#4299E1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''

ANALYSIS_SVG = '''<svg width="800px" height="800px" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M3 3V21" stroke="#4299E1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M21 21H3" stroke="#4299E1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M7 16L12.25 10.75L15.75 14.25L21 9" stroke="#4299E1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''

PLAY_SVG = '''<svg width="800px" height="800px" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M5 3L19 12L5 21V3Z" fill="#4299E1"/>
</svg>'''

AI_SVG = '''<svg width="800px" height="800px" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
<circle cx="12" cy="12" r="10" stroke="#4299E1" stroke-width="2"/>
<path d="M12 6C10 6 8 7 8 9C8 10.5 9 11.5 10 12C8 12.5 7 13.5 7 15C7 17 9 18 12 18C15 18 17 17 17 15C17 13.5 16 12.5 14 12C15 11.5 16 10.5 16 9C16 7 14 6 12 6Z" fill="#4299E1"/>
<circle cx="9.5" cy="9.5" r="1.5" fill="white"/>
<circle cx="14.5" cy="9.5" r="1.5" fill="white"/>
</svg>'''

def svg_to_icon(svg_data, size=32):
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    renderer = QSvgRenderer(QByteArray(svg_data.encode('utf-8')))
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)

# ========== SECURITY HELPER FUNCTIONS ==========

def sanitize_text(text, max_length=1000):
    if not text:
        return ""
    clean = str(text).strip()[:max_length]
    clean = re.sub(r'<[^>]*>', '', clean)
    clean = html.escape(clean)
    dangerous_patterns = [
        r'(?i)<script.*?>.*?</script.*?>',
        r'(?i)javascript\s*:',
        r'(?i)data\s*:',
        r'(?i)vbscript\s*:',
        r'on\w+\s*=',
        r'<iframe',
        r'<object',
        r'<embed',
        r'<applet',
        r'<meta',
        r'<link',
        r'<style',
    ]
    for pattern in dangerous_patterns:
        clean = re.sub(pattern, '', clean, flags=re.IGNORECASE | re.DOTALL)
    return clean

def validate_image_file(image_data):
    if not image_data or len(image_data) == 0:
        return False, None, "Empty image data"
    if len(image_data) > MAX_IMAGE_SIZE:
        return False, None, f"Image exceeds maximum size of {MAX_IMAGE_SIZE//1024//1024}MB"
    magic = image_data[:8]
    detected_type = None
    for magic_bytes, fmt in IMAGE_MAGIC_BYTES.items():
        if magic.startswith(magic_bytes):
            detected_type = fmt
            break
    if not detected_type and image_data[:2] == b'\xff\xd8':
        detected_type = 'jpeg'
    if not detected_type and magic.startswith(b'RIFF') and len(image_data) > 12 and image_data[8:12] == b'WEBP':
        detected_type = 'webp'
    if not detected_type:
        return False, None, "Invalid image format or corrupted file"
    try:
        img = Image.open(io.BytesIO(image_data))
        if img.mode not in ('RGB', 'L'):
            img = img.convert('RGB')
        if img.width > 4000 or img.height > 4000:
            img.thumbnail((4000, 4000), Image.Resampling.LANCZOS)
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=85, optimize=True, progressive=False)
        sanitized_data = output.getvalue()
        return True, sanitized_data, None
    except Exception as e:
        return False, None, f"Image processing failed: {str(e)}"

# ========== ENHANCED PSYCHOLOGICAL ANALYSIS CLASSES ==========

class StudentPerformanceAnalyzer:
    SCORE_THRESHOLDS = {'high': 70, 'medium_min': 40, 'low': 40}
    DIFFICULTY_THRESHOLDS = {'easy_max': 2, 'medium': 3, 'hard_min': 4}
    
    ANALYSIS_CASES = {
        ('high', 'easy'): {
            'id': 1, 'symbol': '✅📗',
            'analysis': {'en': 'Excellent student with high confidence and competence. May underestimate future challenges.'},
            'psychological_profile': {'en': 'High confidence, academic intelligence, may tend to slight arrogance'},
            'recommendations': {'en': 'Provide advanced materials, warn against arrogance, encourage helping others'},
            'accuracy': 0.95, 'risk_level': 'low'
        },
        ('high', 'medium'): {
            'id': 2, 'symbol': '✅📘',
            'analysis': {'en': 'Student with perfect balance between performance and self-assessment. High metacognitive awareness.'},
            'psychological_profile': {'en': 'Psychologically mature, aware, balanced, high self-assessment ability'},
            'recommendations': {'en': 'Continue same approach, encourage innovation, role model for others'},
            'accuracy': 0.90, 'risk_level': 'low'
        },
        ('high', 'hard'): {
            'id': 3, 'symbol': '✅📕',
            'analysis': {'en': 'Genius student who excels despite difficulties. High psychological flexibility and adaptability.'},
            'psychological_profile': {'en': 'Exceptional intelligence, high flexibility, persistence, loves challenges'},
            'recommendations': {'en': 'Advanced enrichment programs, competition participation, guidance towards excellence'},
            'accuracy': 0.88, 'risk_level': 'medium'
        },
        ('medium', 'easy'): {
            'id': 4, 'symbol': '⚠️📗',
            'analysis': {'en': 'Student with potential but underutilized. Average performance despite easy exam indicates lack of motivation or focus.'},
            'psychological_profile': {'en': 'High potential underutilized, may suffer from attention deficit or low motivation'},
            'recommendations': {'en': 'Motivation, goal setting, diversify learning methods, monitor focus'},
            'accuracy': 0.70, 'risk_level': 'medium'
        },
        ('medium', 'medium'): {
            'id': 5, 'symbol': '⚠️📘',
            'analysis': {'en': 'Student on the normal track. Performance and assessment are aligned. Needs continuous encouragement to develop.'},
            'psychological_profile': {'en': 'Normal, balanced, needs motivation to reach next level'},
            'recommendations': {'en': 'Continuous encouragement, gradual goal setting, diversify educational activities'},
            'accuracy': 0.85, 'risk_level': 'low'
        },
        ('medium', 'hard'): {
            'id': 6, 'symbol': '⚠️📕',
            'analysis': {'en': 'Student who makes clear effort but needs academic support. Aware of difficulty - positive indicator.'},
            'psychological_profile': {'en': 'Hardworking, aware of difficulties, needs confidence building and academic support'},
            'recommendations': {'en': 'Intensive academic support, confidence building, study groups, review basics'},
            'accuracy': 0.80, 'risk_level': 'high'
        },
        ('low', 'easy'): {
            'id': 7, 'symbol': '❌📗',
            'analysis': {'en': 'Dangerous situation! Student suffers from severe weakness with no reality awareness. Needs immediate intervention.'},
            'psychological_profile': {'en': 'Severe weakness in self-assessment, lack of metacognitive awareness, needs academic rescue'},
            'recommendations': {'en': '⚠️ Immediate intervention! Comprehensive diagnosis, intensive remedial plan, review basics from scratch'},
            'accuracy': 0.95, 'risk_level': 'critical'
        },
        ('low', 'hard'): {
            'id': 8, 'symbol': '❌📕',
            'analysis': {'en': 'Student clearly suffers and is aware of their difficulty. Needs intensive psychological and academic support.'},
            'psychological_profile': {'en': 'Suffering academically and psychologically, aware of problem (positive point), needs comprehensive support'},
            'recommendations': {'en': 'Psychological support first, then academic, extra time, customized education, continuous monitoring'},
            'accuracy': 0.92, 'risk_level': 'critical'
        }
    }
    
    def __init__(self, student_name: str, score_percentage: float, difficulty_rating: int, lang='en'):
        self.student_name = student_name
        self.score_percentage = score_percentage
        self.difficulty_rating = difficulty_rating
        self.lang = lang
        self.score_level = self._classify_score(score_percentage)
        self.difficulty_level = self._classify_difficulty(difficulty_rating)
        self.case_key = (self.score_level, self.difficulty_level)
        self.case_data = self.ANALYSIS_CASES.get(self.case_key)
        self.analysis_result = self._generate_analysis()
    
    def _classify_score(self, score: float) -> str:
        if score >= self.SCORE_THRESHOLDS['high']:
            return 'high'
        elif score >= self.SCORE_THRESHOLDS['medium_min']:
            return 'medium'
        else:
            return 'low'
    
    def _classify_difficulty(self, difficulty: int) -> str:
        if difficulty <= self.DIFFICULTY_THRESHOLDS['easy_max']:
            return 'easy'
        elif difficulty == self.DIFFICULTY_THRESHOLDS['medium']:
            return 'medium'
        else:
            return 'hard'
    
    def _generate_analysis(self) -> dict:
        if not self.case_data:
            return {
                'case_id': 0, 'symbol': '❓',
                'analysis': {'en': 'Case not recognized.'},
                'psychological_profile': {'en': 'Not available'},
                'recommendations': {'en': 'Please verify inputs'},
                'accuracy': 0.0, 'risk_level': 'unknown'
            }
        return {
            'case_id': self.case_data['id'],
            'symbol': self.case_data['symbol'],
            'analysis': self.case_data['analysis'],
            'psychological_profile': self.case_data['psychological_profile'],
            'recommendations': self.case_data['recommendations'],
            'accuracy': self.case_data['accuracy'],
            'risk_level': self.case_data['risk_level'],
            'score_level': self.score_level,
            'difficulty_level': self.difficulty_level,
            'score_percentage': self.score_percentage,
            'difficulty_rating': self.difficulty_rating
        }
    
    def get_detailed_analysis(self) -> dict:
        # Use translation keys for names
        case_name_key = f'case_{self.analysis_result["case_id"]}_name' if self.analysis_result["case_id"] > 0 else 'case_unknown'
        analysis_key = f'case_{self.analysis_result["case_id"]}_analysis' if self.analysis_result["case_id"] > 0 else 'case_unknown_analysis'
        profile_key = f'case_{self.analysis_result["case_id"]}_profile' if self.analysis_result["case_id"] > 0 else 'case_unknown_profile'
        rec_key = f'case_{self.analysis_result["case_id"]}_rec' if self.analysis_result["case_id"] > 0 else 'case_unknown_rec'
        
        # We'll use the parent's tr method to get translated strings
        return {
            'student': self.student_name,
            'score_percentage': self.score_percentage,
            'difficulty_rating': self.difficulty_rating,
            'score_level': self.score_level,
            'difficulty_level': self.difficulty_level,
            'case_id': self.analysis_result['case_id'],
            'symbol': self.analysis_result['symbol'],
            'case_name_key': case_name_key,
            'analysis_key': analysis_key,
            'profile_key': profile_key,
            'rec_key': rec_key,
            'analysis': self.analysis_result['analysis'][self.lang],
            'psychological_profile': self.analysis_result['psychological_profile'][self.lang],
            'recommendations': self.analysis_result['recommendations'][self.lang],
            'accuracy': self.analysis_result['accuracy'],
            'risk_level': self.analysis_result['risk_level']
        }


class ClassPerformanceAnalyzer:
    def __init__(self, students_data: list, lang='en'):
        self.students = students_data
        self.lang = lang
        self.analyses = []
        for student in students_data:
            analyzer = StudentPerformanceAnalyzer(
                student['name'],
                student['score_percentage'],
                student['difficulty_rating'],
                lang
            )
            self.analyses.append(analyzer)
        self.summary = self._generate_class_summary()
    
    def _generate_class_summary(self) -> dict:
        summary = {
            'total_students': len(self.analyses),
            'cases_distribution': {},
            'risk_distribution': {'low': 0, 'medium': 0, 'high': 0, 'critical': 0},
            'average_score': 0,
            'average_difficulty': 0,
            'critical_cases': []
        }
        total_score = 0
        total_difficulty = 0
        for analysis in self.analyses:
            result = analysis.analysis_result
            case_key = f"{result['symbol']} {self._get_case_name(result['case_id'])}"
            summary['cases_distribution'][case_key] = summary['cases_distribution'].get(case_key, 0) + 1
            risk = result['risk_level']
            summary['risk_distribution'][risk] = summary['risk_distribution'].get(risk, 0) + 1
            if risk == 'critical':
                summary['critical_cases'].append({
                    'name': analysis.student_name,
                    'analysis': result['analysis'][self.lang],
                    'recommendations': result['recommendations'][self.lang]
                })
            total_score += analysis.score_percentage
            total_difficulty += analysis.difficulty_rating
        if self.analyses:
            summary['average_score'] = total_score / len(self.analyses)
            summary['average_difficulty'] = total_difficulty / len(self.analyses)
        return summary
    
    def _get_case_name(self, case_id):
        key = f'case_{case_id}_name' if case_id > 0 else 'case_unknown'
        from .translations import TRANSLATIONS  # This will work when imported as module
        return TRANSLATIONS[self.lang].get(key, 'Unknown')


# ========== QUESTION DIALOG ==========
class QuestionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.setWindowTitle(self.tr('add_question_title'))
        self.setMinimumSize(650, 600)
        self.resize(650, 600)
        self.setStyleSheet("""
            QDialog { background-color: #FFFFFF; border-radius: 12px; color: black; }
            QLabel { color: black; font-size: 14px; font-weight: 500; }
            QGroupBox { color: black; border: 1px solid #E2E8F0; border-radius: 8px; margin-top: 10px; padding-top: 10px; font-weight: 600; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px 0 5px; color: black; }
            QTextEdit, QLineEdit, QComboBox, QSpinBox { border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px; font-size: 14px; background: white; color: black; min-height: 20px; }
            QTextEdit:focus, QLineEdit:focus, QComboBox:focus, QSpinBox:focus { border-color: #4299E1; outline: none; color: black; }
            QPushButton { background: #4299E1; color: white; padding: 10px 20px; border-radius: 8px; border: none; font-weight: 600; font-size: 14px; min-width: 100px; }
            QPushButton:hover { background: #3182CE; }
            QPushButton#addOptionBtn { background: #48BB78; min-width: 120px; }
            QPushButton#addOptionBtn:hover { background: #38A169; }
            QPushButton#imageBtn { background: #EDF2F7; color: #2D3748; border: 1px solid #E2E8F0; }
            QPushButton#imageBtn:hover { background: #E2E8F0; }
            QComboBox { min-width: 150px; }
            QCheckBox { spacing: 8px; font-size: 14px; }
        """)
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignRight)
        form_layout.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)
        form_layout.setSpacing(15)
        
        self.question_input = QTextEdit()
        self.question_input.setPlaceholderText(self.tr('placeholder_question'))
        self.question_input.setMaximumHeight(100)
        form_layout.addRow(self.tr('question_label'), self.question_input)
        
        self.points_spin = QSpinBox()
        self.points_spin.setRange(1, 100)
        self.points_spin.setValue(1)
        self.points_spin.setFixedWidth(100)
        form_layout.addRow(self.tr('points_label'), self.points_spin)
        
        self.answer_type = QComboBox()
        self.answer_type.addItems(["Multiple Choice", "Text Answer"])
        self.answer_type.setCurrentText("Multiple Choice")
        self.answer_type.currentTextChanged.connect(self.toggle_answer_type)
        form_layout.addRow(self.tr('answer_type_label'), self.answer_type)
        
        image_layout = QHBoxLayout()
        self.image_btn = QPushButton(self.tr('add_image_btn'))
        self.image_btn.setObjectName("imageBtn")
        self.image_btn.setFixedWidth(120)
        self.image_btn.clicked.connect(self.select_image)
        self.image_label = QLabel(self.tr('no_image_selected'))
        self.image_label.setStyleSheet("color: #718096; font-style: italic;")
        image_layout.addWidget(self.image_btn)
        image_layout.addWidget(self.image_label, 1)
        form_layout.addRow(self.tr('image_label'), image_layout)
        main_layout.addLayout(form_layout)
        
        self.options_group = QGroupBox(self.tr('options_group'))
        self.options_group.setVisible(True)
        options_layout = QVBoxLayout(self.options_group)
        options_layout.setSpacing(10)
        self.options_container = QWidget()
        self.options_layout = QVBoxLayout(self.options_container)
        self.options_layout.setContentsMargins(0, 0, 0, 0)
        self.options_layout.setSpacing(8)
        self.add_option_btn = QPushButton(self.tr('add_option_btn'))
        self.add_option_btn.setObjectName("addOptionBtn")
        self.add_option_btn.setFixedWidth(150)
        self.add_option_btn.clicked.connect(self.add_option)
        options_layout.addWidget(self.options_container)
        options_layout.addWidget(self.add_option_btn, 0, Qt.AlignLeft)
        main_layout.addWidget(self.options_group)
        
        self.text_group = QGroupBox(self.tr('text_answer_group'))
        self.text_group.setVisible(False)
        text_layout = QVBoxLayout(self.text_group)
        self.correct_answer_input = QLineEdit()
        self.correct_answer_input.setPlaceholderText(self.tr('placeholder_correct_answer'))
        text_layout.addWidget(QLabel(self.tr('correct_answer_label')))
        text_layout.addWidget(self.correct_answer_input)
        main_layout.addWidget(self.text_group)
        
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        ok_btn = button_box.button(QDialogButtonBox.Ok)
        ok_btn.setText(self.tr('save_question_btn'))
        ok_btn.setStyleSheet("background: #48BB78; min-width: 120px;")
        ok_btn.setFixedHeight(40)
        cancel_btn = button_box.button(QDialogButtonBox.Cancel)
        cancel_btn.setText(self.tr('cancel_btn'))
        cancel_btn.setStyleSheet("background: #A0AEC0; min-width: 120px;")
        cancel_btn.setFixedHeight(40)
        main_layout.addWidget(button_box)
        
        self.toggle_answer_type()
        self.add_option()
        self.image_path = None
        self.image_data_sanitized = None

    def tr(self, key, **kwargs):
        return self.parent_window.tr(key, **kwargs) if self.parent_window else key

    def select_image(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Select Exercise Image", "", "Images (*.png *.jpg *.jpeg *.bmp *.gif *.webp)")
        if file_name:
            try:
                with open(file_name, "rb") as f:
                    raw_data = f.read()
                is_valid, sanitized, error = validate_image_file(raw_data)
                if not is_valid:
                    QMessageBox.warning(self, self.tr('msg_invalid_image'), self.tr('msg_image_rejected', error=error))
                    return
                self.image_path = file_name
                self.image_data_sanitized = sanitized
                self.image_label.setText(os.path.basename(file_name) + " (sanitized)")
            except Exception as e:
                QMessageBox.critical(self, "Error", self.tr('msg_error_reading_image', error=str(e)))

    def toggle_answer_type(self):
        current_text = self.answer_type.currentText()
        if current_text == "Multiple Choice":
            self.options_group.setVisible(True)
            self.text_group.setVisible(False)
        else:
            QMessageBox.information(
                self, 
                self.tr('msg_coming_soon'), 
                self.tr('msg_text_answer_coming_soon')
            )
            self.answer_type.blockSignals(True)
            self.answer_type.setCurrentText("Multiple Choice")
            self.answer_type.blockSignals(False)
            self.options_group.setVisible(True)
            self.text_group.setVisible(False)

    def add_option(self):
        option_widget = QWidget()
        option_layout = QHBoxLayout(option_widget)
        option_layout.setContentsMargins(0, 0, 0, 0)
        option_input = QLineEdit()
        option_input.setPlaceholderText(self.tr('placeholder_option'))
        option_input.setMinimumWidth(300)
        correct_check = QCheckBox("Correct")
        correct_check.setStyleSheet("""
            QCheckBox { spacing: 8px; margin-left: 10px; color: black; }
            QCheckBox::indicator { width: 18px; height: 18px; border: 2px solid #4299E1; border-radius: 4px; background: white; }
            QCheckBox::indicator:checked { background-color: #4299E1; border: 2px solid #4299E1; }
            QCheckBox::indicator:checked:hover { background-color: #3182CE; border: 2px solid #3182CE; }
            QCheckBox::indicator:hover { border: 2px solid #4299E1; }
        """)
        remove_btn = QPushButton("✕")
        remove_btn.setFixedSize(30, 30)
        remove_btn.setStyleSheet("""
            QPushButton { background: #F56565; color: white; border-radius: 15px; font-size: 14px; font-weight: bold; border: none; }
            QPushButton:hover { background: #E53E3E; }
        """)
        remove_btn.clicked.connect(lambda: self.remove_option(option_widget))
        option_layout.addWidget(option_input, 4)
        option_layout.addWidget(correct_check, 1)
        option_layout.addWidget(remove_btn)
        self.options_layout.addWidget(option_widget)
    
    def remove_option(self, widget):
        widget.deleteLater()

    def get_question_data(self):
        question_text = sanitize_text(self.question_input.toPlainText(), MAX_QUESTION_LENGTH)
        if not question_text or len(question_text.strip()) < 5:
            raise ValueError(self.tr('msg_question_too_short'))
        answer_type_text = self.answer_type.currentText()
        question_data = {"question": question_text, "points": self.points_spin.value(), "answer_type": answer_type_text}
        if self.image_data_sanitized:
            try:
                encoded = base64.b64encode(self.image_data_sanitized).decode('utf-8')
                question_data["image"] = encoded
            except Exception as e:
                raise ValueError(f"Error encoding image: {str(e)}")
        if answer_type_text == "Multiple Choice":
            question_data["answers"] = []
            has_correct_answer = False
            for i in range(self.options_layout.count()):
                option_widget = self.options_layout.itemAt(i).widget()
                if option_widget:
                    option_input = option_widget.findChild(QLineEdit)
                    correct_check = option_widget.findChild(QCheckBox)
                    if option_input and correct_check:
                        option_text = sanitize_text(option_input.text(), MAX_OPTION_LENGTH)
                        if option_text.strip():
                            is_correct = correct_check.isChecked()
                            if is_correct:
                                has_correct_answer = True
                            question_data["answers"].append({"option": option_text, "correct": is_correct})
            if len(question_data["answers"]) < 2:
                raise ValueError(self.tr('msg_at_least_2_options'))
            if not has_correct_answer:
                raise ValueError(self.tr('msg_at_least_one_correct'))
        else:
            correct_answer = sanitize_text(self.correct_answer_input.text().strip(), MAX_OPTION_LENGTH)
            if not correct_answer:
                raise ValueError(self.tr('msg_correct_answer_empty'))
            question_data["answers"] = [{"correct_answer": correct_answer, "points": question_data["points"]}]
        return json.dumps(question_data, ensure_ascii=False)


class QuizPreviewDialog(QDialog):
    def __init__(self, exam_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Quiz Preview")
        self.setMinimumSize(800, 600)
        layout = QVBoxLayout()
        self.setLayout(layout)
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        content_widget = QWidget()
        content_layout = QVBoxLayout()
        content_widget.setLayout(content_layout)
        scroll_area.setWidget(content_widget)
        layout.addWidget(scroll_area)
        duration_label = QLabel(f"<b>Exam Duration:</b> {exam_data['duration']} minutes")
        content_layout.addWidget(duration_label)
        content_layout.addWidget(QLabel(""))
        for i, question in enumerate(exam_data['questions'], 1):
            group_box = QGroupBox(f"Question {i} ({question['points']} points)")
            box_layout = QVBoxLayout()
            group_box.setLayout(box_layout)
            box_layout.addWidget(QLabel(f"<b>{question['question']}</b>"))
            if 'image' in question and question['image']:
                try:
                    image_data = base64.b64decode(question['image'])
                    pixmap = QPixmap()
                    pixmap.loadFromData(image_data)
                    if not pixmap.isNull():
                        label = QLabel()
                        label.setPixmap(pixmap.scaledToWidth(400, Qt.SmoothTransformation))
                        box_layout.addWidget(label)
                except:
                    pass
            answer_type = QLabel(f"<b>Answer Type:</b> {question['answer_type']}")
            box_layout.addWidget(answer_type)
            if question['answer_type'] == "Multiple Choice":
                box_layout.addWidget(QLabel("<b>Options:</b>"))
                for j, answer in enumerate(question['answers'], 1):
                    prefix = "✓" if answer['correct'] else "○"
                    option_label = QLabel(f"{prefix} {j}. {answer['option']}")
                    box_layout.addWidget(option_label)
            else:
                box_layout.addWidget(QLabel("<b>Text Answer Field</b>"))
            content_layout.addWidget(group_box)
            content_layout.addSpacing(20)
        button_box = QDialogButtonBox(QDialogButtonBox.Close)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        self.setStyleSheet("""
            QDialog { background-color: #FFFFFF; border-radius: 12px; }
            QGroupBox { border: 1px solid #E2E8F0; border-radius: 12px; margin-top: 10px; padding: 15px; background: white; }
            QLabel { font-size: 14px; margin: 5px 0; }
            QPushButton { background: #4299E1; color: white; padding: 10px 20px; border-radius: 8px; border: none; font-weight: 600; min-width: 100px; }
            QPushButton:hover { background: #3182CE; }
        """)


# ========== STUDENT ANALYSIS POPUP DIALOG ==========
class StudentAnalysisDialog(QDialog):
    def __init__(self, student_name, analysis_data, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.setWindowTitle(self.tr('analysis_title', name=student_name))
        self.setMinimumSize(500, 400)
        self.setStyleSheet("""
            QDialog { background-color: #FFFFFF; border-radius: 12px; }
            QLabel { color: #2D3748; font-size: 14px; }
            QLabel#title { font-size: 18px; font-weight: bold; color: #1A202C; }
            QGroupBox { border: 1px solid #E2E8F0; border-radius: 8px; margin-top: 10px; padding: 15px; background: white; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #2D3748; font-weight: 600; }
            QPushButton { background: #4299E1; color: white; padding: 8px 20px; border-radius: 8px; border: none; font-weight: 600; }
            QPushButton:hover { background: #3182CE; }
        """)
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        self.setLayout(layout)
        
        # Header
        title = QLabel(self.tr('analysis_header', name=student_name))
        title.setObjectName("title")
        layout.addWidget(title)
        
        # Student info
        info_layout = QHBoxLayout()
        info_layout.addWidget(QLabel(self.tr('analysis_score', score=analysis_data.get('score_percentage', 0))))
        info_layout.addWidget(QLabel(self.tr('analysis_difficulty', difficulty=analysis_data.get('difficulty_rating', 0))))
        case_name = self.tr(analysis_data.get('case_name_key', 'case_unknown'))
        info_layout.addWidget(QLabel(self.tr('analysis_case', symbol=analysis_data.get('symbol', ''), case=case_name)))
        info_layout.addStretch()
        layout.addLayout(info_layout)
        
        # Analysis
        analysis_group = QGroupBox(self.tr('analysis_group'))
        analysis_layout = QVBoxLayout()
        analysis_label = QLabel(analysis_data.get('analysis', 'No analysis available'))
        analysis_label.setWordWrap(True)
        analysis_layout.addWidget(analysis_label)
        analysis_group.setLayout(analysis_layout)
        layout.addWidget(analysis_group)
        
        # Psychological Profile
        profile_group = QGroupBox(self.tr('profile_group'))
        profile_layout = QVBoxLayout()
        profile_label = QLabel(analysis_data.get('psychological_profile', 'No profile available'))
        profile_label.setWordWrap(True)
        profile_layout.addWidget(profile_label)
        profile_group.setLayout(profile_layout)
        layout.addWidget(profile_group)
        
        # Recommendations
        rec_group = QGroupBox(self.tr('rec_group'))
        rec_layout = QVBoxLayout()
        rec_label = QLabel(analysis_data.get('recommendations', 'No recommendations available'))
        rec_label.setWordWrap(True)
        rec_layout.addWidget(rec_label)
        rec_group.setLayout(rec_layout)
        layout.addWidget(rec_group)
        
        # Accuracy and Risk Level
        meta_layout = QHBoxLayout()
        meta_layout.addWidget(QLabel(self.tr('analysis_accuracy', acc=analysis_data.get('accuracy', 0)*100)))
        risk = analysis_data.get('risk_level', 'unknown')
        risk_color = {
            'low': '#48BB78',
            'medium': '#ECC94B',
            'high': '#ED8936',
            'critical': '#F56565'
        }.get(risk, '#A0AEC0')
        risk_label = QLabel(self.tr('analysis_risk', risk=risk.upper()))
        risk_label.setStyleSheet(f"color: {risk_color}; font-weight: bold;")
        meta_layout.addWidget(risk_label)
        meta_layout.addStretch()
        layout.addLayout(meta_layout)
        
        # Close button
        close_btn = QPushButton(self.tr('close_btn'))
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignCenter)
    
    def tr(self, key, **kwargs):
        return self.parent_window.tr(key, **kwargs) if self.parent_window else key


# ========== ANALYTICS WIDGET ==========
class AnalyticsWidget(QWidget):
    def __init__(self, results_data, teacher_difficulty=None, parent=None):
        super().__init__(parent)
        self.results_data = results_data
        self.teacher_difficulty = teacher_difficulty
        self.parent_window = parent
        self.setStyleSheet("""
            QWidget { background-color: #F7FAFC; }
            QTabWidget::pane { border: 1px solid #E2E8F0; border-radius: 12px; background: white; padding: 5px; }
            QTabWidget::tab-bar { background: transparent; }
            QTabBar { background: transparent; }
            QTabBar::tab { background: #EDF2F7; padding: 8px 16px; margin-right: 2px; border-top-left-radius: 8px; border-top-right-radius: 8px; }
            QTabBar::tab:selected { background: #4299E1; color: white; font-weight: 700; }
            QPushButton { background: #4299E1; color: white; padding: 8px 16px; border-radius: 6px; border: none; font-weight: 600; font-size: 13px; }
            QPushButton:hover { background: #3182CE; }
            QPushButton#refreshBtn { background: #48BB78; padding: 6px 14px; font-size: 12px; }
            QPushButton#refreshBtn:hover { background: #38A169; }
            QPushButton#analyseBtn { background: #6B46C1; padding: 4px 12px; font-size: 11px; }
            QPushButton#analyseBtn:hover { background: #553C9A; }
            QTableWidget { border: 1px solid #E2E8F0; border-radius: 8px; }
            QHeaderView::section { background-color: #4299E1; color: white; font-weight: bold; padding: 6px; }
        """)
        self.initUI()
        self.load_results(results_data)
    
    def initUI(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        title = QLabel(self.tr('analytics_title'))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("background: transparent; font-size: 18pt; font-weight: bold;")
        layout.addWidget(title)
        self.results_tabs = QTabWidget()
        self.refresh_btn = QPushButton(self.tr('refresh_btn'))
        self.refresh_btn.setObjectName("refreshBtn")
        self.refresh_btn.setFixedHeight(28)
        self.refresh_btn.clicked.connect(self.refresh_results)
        self.results_tabs.setCornerWidget(self.refresh_btn, Qt.TopRightCorner)
        
        # Overview tab
        overview_widget = QWidget()
        overview_layout = QVBoxLayout()
        overview_layout.setContentsMargins(10, 10, 10, 10)
        overview_layout.setSpacing(15)
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(10)
        self.total_students_card = self.create_metric_card(self.tr('metric_total_students'), "0", "#4299E1")
        self.avg_score_card = self.create_metric_card(self.tr('metric_avg_score'), "0%", "#48BB78")
        self.completion_rate_card = self.create_metric_card(self.tr('metric_completion'), "0%", "#ED8936")
        self.avg_difficulty_card = self.create_metric_card(self.tr('metric_avg_difficulty'), "0/5", "#9F7AEA")
        metrics_layout.addWidget(self.total_students_card)
        metrics_layout.addWidget(self.avg_score_card)
        metrics_layout.addWidget(self.completion_rate_card)
        metrics_layout.addWidget(self.avg_difficulty_card)
        overview_layout.addLayout(metrics_layout)
        self.difficulty_explanation_container = QWidget()
        self.difficulty_explanation_layout = QVBoxLayout()
        self.difficulty_explanation_container.setLayout(self.difficulty_explanation_layout)
        overview_layout.addWidget(self.difficulty_explanation_container)
        overview_widget.setLayout(overview_layout)
        self.results_tabs.addTab(overview_widget, self.tr('tab_overview'))
        
        # Psychological Analysis tab
        psych_widget = QWidget()
        psych_layout = QVBoxLayout()
        psych_layout.setContentsMargins(10, 10, 10, 10)
        self.psychological_table = QTableWidget()
        self.psychological_table.setColumnCount(5)
        self.psychological_table.setHorizontalHeaderLabels([
            self.tr('table_header_student'), 
            self.tr('table_header_score'), 
            self.tr('table_header_difficulty'), 
            self.tr('table_header_case'), 
            self.tr('table_header_analyse')
        ])
        self.psychological_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.psychological_table.setEditTriggers(QTableWidget.NoEditTriggers)
        psych_layout.addWidget(self.psychological_table)
        psych_widget.setLayout(psych_layout)
        self.results_tabs.addTab(psych_widget, self.tr('tab_psych'))
        
        layout.addWidget(self.results_tabs)
    
    def tr(self, key, **kwargs):
        return self.parent_window.tr(key, **kwargs) if self.parent_window else key

    def create_metric_card(self, title, value, color):
        card = QGroupBox()
        card.setStyleSheet(f"""
            QGroupBox {{ border: 2px solid {color}; border-radius: 10px; background: white; padding: 8px 12px; min-height: 50px; max-height: 70px; }}
            QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #718096; font-size: 11px; font-weight: 600; }}
        """)
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 15, 5, 5)
        layout.setSpacing(2)
        value_label = QLabel(value)
        value_label.setStyleSheet(f"font-size: 20px; color: {color}; font-weight: 700;")
        value_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(value_label)
        card.setLayout(layout)
        card.setTitle(title)
        return card
    
    def create_difficulty_explanation(self, teacher_val, avg_student):
        explanation_widget = QWidget()
        explanation_layout = QVBoxLayout()
        explanation_widget.setLayout(explanation_layout)
        explanation_widget.setStyleSheet("""
            QWidget { background-color: #F7FAFC; border-radius: 12px; padding: 15px; margin: 5px 0; border: 1px solid #E2E8F0; }
            QLabel { color: #2D3748; font-size: 13px; padding: 2px 0; }
            QLabel#title { font-weight: 700; font-size: 14px; color: #1A202C; }
        """)
        title = QLabel(self.tr('difficulty_explanation_title'))
        title.setObjectName("title")
        explanation_layout.addWidget(title)
        explanation = QLabel(self.tr('difficulty_explanation_text'))
        explanation.setWordWrap(True)
        explanation_layout.addWidget(explanation)
        if teacher_val is not None and avg_student is not None:
            diff = avg_student - teacher_val
            interpretation = QLabel()
            interpretation.setWordWrap(True)
            if diff > 0.3:
                interpretation.setText(self.tr('difficulty_harder', diff=diff))
                interpretation.setStyleSheet("background-color: #FED7D7; border: 1px solid #FC8181; border-radius: 8px; padding: 10px; color: #742A2A;")
            elif diff < -0.3:
                interpretation.setText(self.tr('difficulty_easier', diff=diff))
                interpretation.setStyleSheet("background-color: #C6F6D5; border: 1px solid #68D391; border-radius: 8px; padding: 10px; color: #22543D;")
            else:
                interpretation.setText(self.tr('difficulty_match', absdiff=abs(diff)))
                interpretation.setStyleSheet("background-color: #FEFCBF; border: 1px solid #F6E05E; border-radius: 8px; padding: 10px; color: #744210;")
            explanation_layout.addWidget(interpretation)
            stats = QLabel(self.tr('difficulty_stats', teacher=teacher_val, student=avg_student))
            stats.setWordWrap(True)
            stats.setStyleSheet("background-color: #EDF2F7; border-radius: 6px; padding: 8px; margin-top: 5px;")
            explanation_layout.addWidget(stats)
        else:
            no_data = QLabel(self.tr('difficulty_no_data'))
            no_data.setWordWrap(True)
            no_data.setStyleSheet("background-color: #EBF8FF; border-radius: 8px; padding: 10px; color: #2A4365;")
            explanation_layout.addWidget(no_data)
        return explanation_widget
    
    def load_results(self, results_data):
        self.results_data = results_data
        self.update_metrics()
        self.update_difficulty_explanation_only()
        self.update_psychological_table()
        self.repaint()
    
    def set_teacher_difficulty(self, diff):
        self.teacher_difficulty = diff
        self.update_difficulty_explanation_only()
    
    def update_metrics(self):
        if not self.results_data:
            return
        total_students = len(self.results_data)
        scores = [r.get('total_score', 0) for r in self.results_data]
        max_scores = [r.get('max_score', 100) for r in self.results_data]
        percentages = [(s/m)*100 if m > 0 else 0 for s, m in zip(scores, max_scores)]
        avg_score = sum(percentages) / len(percentages) if percentages else 0
        completed = len([r for r in self.results_data if r.get('completed', False)])
        completion_rate = (completed / total_students * 100) if total_students > 0 else 0
        self.total_students_card.layout().itemAt(0).widget().setText(str(total_students))
        self.avg_score_card.layout().itemAt(0).widget().setText(f"{avg_score:.1f}%")
        self.completion_rate_card.layout().itemAt(0).widget().setText(f"{completion_rate:.1f}%")
        difficulty_ratings = [r.get('difficulty_rating', 0) for r in self.results_data if isinstance(r.get('difficulty_rating'), (int, float))]
        avg_difficulty = sum(difficulty_ratings) / len(difficulty_ratings) if difficulty_ratings else 0
        self.avg_difficulty_card.layout().itemAt(0).widget().setText(f"{avg_difficulty:.1f}/5")
    
    def update_difficulty_explanation_only(self):
        while self.difficulty_explanation_layout.count():
            child = self.difficulty_explanation_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        if self.teacher_difficulty is not None:
            teacher_val = self.teacher_difficulty / 20.0
        else:
            teacher_val = None
        ratings = []
        for r in self.results_data:
            diff = r.get('difficulty_rating')
            if isinstance(diff, (int, float)):
                if 1 <= diff <= 10:
                    ratings.append(float(diff))
                elif 0 <= diff <= 5:
                    ratings.append(float(diff))
        avg_student = sum(ratings) / len(ratings) if ratings else None
        explanation = self.create_difficulty_explanation(teacher_val, avg_student)
        self.difficulty_explanation_layout.addWidget(explanation)
    
    def update_psychological_table(self):
        table = self.psychological_table
        table.setRowCount(len(self.results_data))
        table.setAlternatingRowColors(True)
        table.setShowGrid(True)
        table.setColumnWidth(4, 100)
        for row, result in enumerate(self.results_data):
            student_name = result.get('student_name', 'Unknown')
            total_score = result.get('total_score', 0)
            max_score = result.get('max_score', 100)
            percentage = (total_score / max_score * 100) if max_score > 0 else 0
            difficulty_rating = result.get('difficulty_rating', 3)
            if not isinstance(difficulty_rating, (int, float)) or difficulty_rating < 1 or difficulty_rating > 5:
                difficulty_rating = 3
            analyzer = StudentPerformanceAnalyzer(student_name, percentage, int(difficulty_rating), 'en')
            analysis = analyzer.get_detailed_analysis()
            
            name_item = QTableWidgetItem(analysis['student'])
            score_item = QTableWidgetItem(f"{analysis['score_percentage']:.1f}%")
            diff_item = QTableWidgetItem(str(analysis['difficulty_rating']))
            case_name = self.tr(analysis.get('case_name_key', 'case_unknown'))
            case_item = QTableWidgetItem(f"{analysis['symbol']} {case_name}")
            for item in (name_item, score_item, diff_item, case_item):
                item.setTextAlignment(Qt.AlignCenter)
            
            table.setItem(row, 0, name_item)
            table.setItem(row, 1, score_item)
            table.setItem(row, 2, diff_item)
            table.setItem(row, 3, case_item)
            
            btn = QPushButton(self.tr('analyse_btn'))
            btn.setObjectName("analyseBtn")
            btn.setFixedSize(80, 28)
            btn.clicked.connect(lambda checked=False, r=row: self.show_analysis_dialog(r))
            table.setCellWidget(row, 4, btn)
            
            risk = analysis['risk_level']
            if risk == 'critical':
                color = QColor('#F56565')
            elif risk == 'high':
                color = QColor('#ED8936')
            elif risk == 'medium':
                color = QColor('#ECC94B')
            else:
                color = QColor('#48BB78')
            for col in range(4):
                item = table.item(row, col)
                if item:
                    item.setBackground(color.lighter(180))
    
    def show_analysis_dialog(self, row):
        result = self.results_data[row]
        student_name = result.get('student_name', 'Unknown')
        total_score = result.get('total_score', 0)
        max_score = result.get('max_score', 100)
        percentage = (total_score / max_score * 100) if max_score > 0 else 0
        difficulty_rating = result.get('difficulty_rating', 3)
        if not isinstance(difficulty_rating, (int, float)) or difficulty_rating < 1 or difficulty_rating > 5:
            difficulty_rating = 3
        analyzer = StudentPerformanceAnalyzer(student_name, percentage, int(difficulty_rating), 'en')
        analysis_data = analyzer.get_detailed_analysis()
        # Add translated strings
        analysis_data['case_name'] = self.tr(analysis_data.get('case_name_key', 'case_unknown'))
        analysis_data['analysis'] = self.tr(analysis_data.get('analysis_key', 'case_unknown_analysis'))
        analysis_data['psychological_profile'] = self.tr(analysis_data.get('profile_key', 'case_unknown_profile'))
        analysis_data['recommendations'] = self.tr(analysis_data.get('rec_key', 'case_unknown_rec'))
        dialog = StudentAnalysisDialog(student_name, analysis_data, self.parent_window)
        dialog.exec()
    
    def refresh_results(self):
        if hasattr(self.parent_window, 'request_results'):
            self.parent_window.request_results()


class ResultsWindow(QDialog):
    def __init__(self, results_data, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.setWindowTitle(self.tr('results_title'))
        self.setMinimumSize(1000, 700)
        self.setStyleSheet("""
            QDialog { background-color: #FFFFFF; border-radius: 12px; }
            QLabel { font-size: 14px; color: #4A5568; }
            QTableWidget { border: 1px solid #E2E8F0; border-radius: 8px; font-size: 14px; background: white; }
            QHeaderView::section { background-color: #4299E1; color: white; padding: 8px; font-weight: bold; }
            QPushButton { background: #4299E1; color: white; padding: 10px 20px; border-radius: 8px; border: none; font-weight: 600; }
            QPushButton:hover { background: #3182CE; }
        """)
        layout = QVBoxLayout()
        self.setLayout(layout)
        title = QLabel("<h2>Exam Results Summary</h2>")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        stats_widget = self.create_stats_widget(results_data)
        layout.addWidget(stats_widget)
        self.results_table = QTableWidget()
        headers = self.tr('results_table_headers')
        self.results_table.setColumnCount(len(headers))
        self.results_table.setHorizontalHeaderLabels(headers)
        self.results_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.results_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.results_table)
        self.load_results(results_data)
    
    def tr(self, key, **kwargs):
        return self.parent_window.tr(key, **kwargs) if self.parent_window else key

    def create_stats_widget(self, results_data):
        stats_widget = QWidget()
        stats_layout = QHBoxLayout()
        stats_widget.setLayout(stats_layout)
        if not results_data:
            return stats_widget
        total_students = len(results_data)
        scores = [r.get('total_score', 0) for r in results_data]
        max_scores = [r.get('max_score', 100) for r in results_data]
        percentages = [s/m*100 if m > 0 else 0 for s, m in zip(scores, max_scores)]
        avg_score = sum(percentages) / len(percentages) if percentages else 0
        completed = len([r for r in results_data if r.get('completed', False)])
        difficulty_ratings = [r.get('difficulty_rating', 0) for r in results_data if r.get('difficulty_rating') is not None]
        avg_difficulty = sum(difficulty_ratings) / len(difficulty_ratings) if difficulty_ratings else 0
        stats_layout.addWidget(self.create_stat_card(self.tr('results_stats_total'), str(total_students), "#4299E1"))
        stats_layout.addWidget(self.create_stat_card(self.tr('results_stats_avg'), f"{avg_score:.1f}%", "#48BB78"))
        stats_layout.addWidget(self.create_stat_card(self.tr('results_stats_completion'), f"{completed/total_students*100:.1f}%", "#ED8936"))
        stats_layout.addWidget(self.create_stat_card(self.tr('results_stats_avg_diff'), f"{avg_difficulty:.1f}/5", "#9F7AEA"))
        stats_layout.addWidget(self.create_stat_card(self.tr('results_stats_high'), f"{max(percentages):.1f}%", "#9F7AEA"))
        stats_layout.addWidget(self.create_stat_card(self.tr('results_stats_low'), f"{min(percentages):.1f}%", "#F56565"))
        return stats_widget
    
    def create_stat_card(self, title, value, color):
        card = QGroupBox()
        card.setStyleSheet(f"QGroupBox {{ border: 2px solid {color}; border-radius: 12px; background: white; padding: 15px; min-height: 80px; min-width: 150px; }}")
        layout = QVBoxLayout()
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 12px; color: #718096; font-weight: 600;")
        value_label = QLabel(value)
        value_label.setStyleSheet(f"font-size: 24px; color: {color}; font-weight: 700;")
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        card.setLayout(layout)
        return card
    
    def load_results(self, results_data):
        self.results_table.setRowCount(len(results_data))
        for row, result in enumerate(results_data):
            student_name = result.get('student_name', 'Unknown')
            total_score = result.get('total_score', 0)
            max_score = result.get('max_score', 100)
            percentage = (total_score / max_score * 100) if max_score > 0 else 0
            time_taken = result.get('time_taken', 'N/A')
            status = self.tr('results_status_completed') if result.get('completed', False) else self.tr('results_status_inprogress')
            timestamp = result.get('timestamp', 'N/A')
            difficulty_rating = result.get('difficulty_rating', 'N/A')
            case_symbol = ""
            if isinstance(difficulty_rating, (int, float)) and 1 <= difficulty_rating <= 5:
                analyzer = StudentPerformanceAnalyzer(student_name, percentage, difficulty_rating, 'en')
                case_symbol = analyzer.analysis_result['symbol']
            else:
                case_symbol = "❓"
            self.results_table.setItem(row, 0, QTableWidgetItem(student_name))
            self.results_table.setItem(row, 1, QTableWidgetItem(f"{total_score}/{max_score}"))
            percentage_item = QTableWidgetItem(f"{percentage:.1f}%")
            self.results_table.setItem(row, 2, percentage_item)
            self.results_table.setItem(row, 3, QTableWidgetItem(str(time_taken)))
            self.results_table.setItem(row, 4, QTableWidgetItem(str(difficulty_rating)))
            self.results_table.setItem(row, 5, QTableWidgetItem(status))
            self.results_table.setItem(row, 6, QTableWidgetItem(case_symbol))
            self.results_table.setItem(row, 7, QTableWidgetItem(timestamp))
            if percentage >= 80:
                color = "#48BB78"
            elif percentage >= 50:
                color = "#ED8936"
            else:
                color = "#F56565"
            for col in range(8):
                item = self.results_table.item(row, col)
                if item:
                    item.setBackground(QColor(color).lighter(160))


# ========== AI GENERATION DIALOG - Coming Soon ==========
class AIGenerationDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("AI Quiz Generation")
        self.setFixedSize(550, 350)
        self.setStyleSheet("""
            QDialog { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #F7FAFC, stop:1 #EDF2F7); border-radius: 16px; }
            QLabel { color: #2D3748; font-size: 14px; font-weight: 500; }
            QLabel#title { font-size: 20px; font-weight: 700; color: #1A202C; padding: 10px 0; }
            QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #9F7AEA, stop:1 #805AD5); color: white; padding: 12px 28px; border-radius: 10px; border: none; font-weight: 600; font-size: 15px; min-width: 130px; }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #805AD5, stop:1 #6B46C1); }
            QPushButton#cancelBtn { background: #EDF2F7; color: #4A5568; }
            QPushButton#cancelBtn:hover { background: #E2E8F0; }
            QGroupBox { border: 2px solid #E2E8F0; border-radius: 12px; margin-top: 15px; padding: 25px 20px 20px 20px; background: white; font-weight: 600; }
            QGroupBox::title { subcontrol-origin: margin; left: 15px; padding: 0 10px; color: #2D3748; font-weight: 600; font-size: 14px; }
            QLineEdit, QSpinBox, QComboBox { border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px; font-size: 14px; background: white; min-height: 25px; }
            QLineEdit:focus, QSpinBox:focus, QComboBox:focus { border-color: #9F7AEA; outline: none; }
        """)
        main_layout = QVBoxLayout()
        main_layout.setSpacing(25)
        main_layout.setContentsMargins(35, 35, 35, 35)
        self.setLayout(main_layout)
        
        title_label = QLabel("🤖 AI Quiz Generation")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        
        coming_soon_widget = QWidget()
        coming_soon_layout = QVBoxLayout()
        coming_soon_widget.setLayout(coming_soon_layout)
        
        coming_soon_icon = QLabel("🚀")
        coming_soon_icon.setAlignment(Qt.AlignCenter)
        coming_soon_icon.setStyleSheet("font-size: 64px;")
        coming_soon_layout.addWidget(coming_soon_icon)
        
        coming_soon_label = QLabel("Coming Soon!")
        coming_soon_label.setAlignment(Qt.AlignCenter)
        coming_soon_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #6c5ce7;")
        coming_soon_layout.addWidget(coming_soon_label)
        
        description_label = QLabel(
            "AI Quiz Generation is currently in development.\n"
            "We're working hard to bring you this feature.\n\n"
            "In the meantime, you can create quizzes manually\n"
            "using the 'Add Question' button."
        )
        description_label.setAlignment(Qt.AlignCenter)
        description_label.setWordWrap(True)
        description_label.setStyleSheet("color: #718096; font-size: 14px;")
        coming_soon_layout.addWidget(description_label)
        
        main_layout.addWidget(coming_soon_widget)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(15)
        close_btn = QPushButton("Close")
        close_btn.setObjectName("cancelBtn")
        close_btn.setFixedHeight(45)
        close_btn.clicked.connect(self.reject)
        buttons_layout.addStretch()
        buttons_layout.addWidget(close_btn)
        buttons_layout.addStretch()
        main_layout.addLayout(buttons_layout)


class ExamSettingsWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.setWindowTitle(self.tr('exam_settings_title'))
        self.setFixedSize(550, 500)
        self.setStyleSheet("""
            QDialog { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #F7FAFC, stop:1 #EDF2F7); border-radius: 16px; }
            QLabel { color: #2D3748; font-size: 14px; font-weight: 500; }
            QLabel#title { font-size: 20px; font-weight: 700; color: #1A202C; padding: 10px 0; }
            QSlider { min-height: 30px; }
            QSlider::groove:horizontal { border: 1px solid #E2E8F0; height: 8px; background: #EDF2F7; border-radius: 4px; }
            QSlider::handle:horizontal { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4299E1, stop:1 #3182CE); border: 2px solid #4299E1; width: 20px; height: 20px; margin: -7px 0; border-radius: 10px; }
            QSlider::handle:horizontal:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3182CE, stop:1 #2B6CB0); border-color: #3182CE; }
            QSlider::sub-page:horizontal { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4299E1, stop:1 #48BB78); border-radius: 4px; }
            QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4299E1, stop:1 #3182CE); color: white; padding: 12px 28px; border-radius: 10px; border: none; font-weight: 600; font-size: 15px; min-width: 130px; }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3182CE, stop:1 #2B6CB0); }
            QPushButton#startBtn { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #48BB78, stop:1 #38A169); font-size: 16px; padding: 14px 32px; }
            QPushButton#startBtn:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #38A169, stop:1 #2F855A); }
            QPushButton#cancelBtn { background: #EDF2F7; color: #4A5568; }
            QPushButton#cancelBtn:hover { background: #E2E8F0; }
            QGroupBox { border: 2px solid #E2E8F0; border-radius: 12px; margin-top: 15px; padding: 25px 20px 20px 20px; background: white; font-weight: 600; }
            QGroupBox::title { subcontrol-origin: margin; left: 15px; padding: 0 10px; color: #2D3748; font-weight: 600; font-size: 14px; }
            QLabel#difficulty_value { font-size: 24px; font-weight: 800; color: #2B6CB0; padding: 8px 18px; min-width: 60px; min-height: 40px; font-family: 'Segoe UI', Arial, sans-serif; }
            QLabel#difficulty_label { font-size: 13px; color: #718096; font-weight: 400; padding: 5px 0; }
            QLabel#duration_value { font-size: 24px; font-weight: 800; color: #6B46C1; padding: 8px 18px; min-width: 110px; min-height: 40px; font-family: 'Segoe UI', Arial, sans-serif; }
            QLineEdit, QSpinBox { border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px; font-size: 14px; background: white; min-height: 25px; }
            QLineEdit:focus, QSpinBox:focus { border-color: #9F7AEA; outline: none; }
        """)
        main_layout = QVBoxLayout()
        main_layout.setSpacing(25)
        main_layout.setContentsMargins(35, 35, 35, 35)
        self.setLayout(main_layout)
        title_label = QLabel(self.tr('exam_settings_subtitle'))
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        form_widget = QWidget()
        form_layout = QFormLayout()
        form_layout.setSpacing(20)
        form_layout.setLabelAlignment(Qt.AlignLeft)
        form_widget.setLayout(form_layout)
        difficulty_group = QGroupBox(self.tr('difficulty_group'))
        difficulty_group_layout = QVBoxLayout()
        difficulty_group_layout.setSpacing(12)
        difficulty_group.setLayout(difficulty_group_layout)
        difficulty_slider_layout = QHBoxLayout()
        difficulty_slider_layout.setSpacing(15)
        self.difficulty_slider = QSlider(Qt.Horizontal)
        self.difficulty_slider.setRange(1, 5)
        self.difficulty_slider.setValue(3)
        self.difficulty_slider.setMinimumHeight(30)
        self.difficulty_slider.setTickPosition(QSlider.TicksBelow)
        self.difficulty_slider.setTickInterval(1)
        self.difficulty_value_label = QLabel("3")
        self.difficulty_value_label.setObjectName("difficulty_value")
        self.difficulty_value_label.setFixedWidth(70)
        self.difficulty_value_label.setAlignment(Qt.AlignCenter)
        self.difficulty_value_label.setMinimumHeight(45)
        self.difficulty_slider.valueChanged.connect(lambda: self.difficulty_value_label.setText(str(self.difficulty_slider.value())))
        difficulty_slider_layout.addWidget(self.difficulty_slider)
        difficulty_slider_layout.addWidget(self.difficulty_value_label)
        difficulty_group_layout.addLayout(difficulty_slider_layout)
        diff_labels_layout = QHBoxLayout()
        diff_labels_layout.setSpacing(10)
        easy_label = QLabel(self.tr('difficulty_easy'))
        easy_label.setObjectName("difficulty_label")
        medium_label = QLabel(self.tr('difficulty_medium'))
        medium_label.setObjectName("difficulty_label")
        medium_label.setAlignment(Qt.AlignCenter)
        hard_label = QLabel(self.tr('difficulty_hard'))
        hard_label.setObjectName("difficulty_label")
        hard_label.setAlignment(Qt.AlignRight)
        diff_labels_layout.addWidget(easy_label)
        diff_labels_layout.addWidget(medium_label)
        diff_labels_layout.addWidget(hard_label)
        difficulty_group_layout.addLayout(diff_labels_layout)
        self.difficulty_description = QLabel("")
        self.difficulty_description.setStyleSheet("color: #4A5568; font-size: 13px; font-style: italic; padding: 8px 0; background: transparent;")
        difficulty_group_layout.addWidget(self.difficulty_description)
        def update_difficulty_description():
            value = self.difficulty_slider.value()
            desc_key = f'difficulty_desc_{value}'
            self.difficulty_description.setText(self.tr(desc_key))
        self.difficulty_slider.valueChanged.connect(update_difficulty_description)
        update_difficulty_description()
        form_layout.addRow(difficulty_group)
        duration_group = QGroupBox(self.tr('duration_group'))
        duration_group_layout = QVBoxLayout()
        duration_group_layout.setSpacing(12)
        duration_group.setLayout(duration_group_layout)
        duration_slider_layout = QHBoxLayout()
        duration_slider_layout.setSpacing(15)
        self.duration_slider = QSlider(Qt.Horizontal)
        self.duration_slider.setRange(10, 3600)
        self.duration_slider.setValue(1800)
        self.duration_slider.setMinimumHeight(30)
        self.duration_value_label = QLabel("30 min")
        self.duration_value_label.setObjectName("duration_value")
        self.duration_value_label.setFixedWidth(130)
        self.duration_value_label.setAlignment(Qt.AlignCenter)
        self.duration_value_label.setMinimumHeight(45)
        def format_duration(seconds):
            if seconds < 60: return f"{seconds} sec"
            elif seconds < 3600: return f"{seconds//60} min"
            else:
                hours = seconds // 3600
                remaining = (seconds % 3600) // 60
                return f"{hours}h {remaining}m" if remaining > 0 else f"{hours} hour"
        self.duration_slider.valueChanged.connect(lambda: self.duration_value_label.setText(format_duration(self.duration_slider.value())))
        duration_slider_layout.addWidget(self.duration_slider)
        duration_slider_layout.addWidget(self.duration_value_label)
        duration_group_layout.addLayout(duration_slider_layout)
        duration_labels_layout = QHBoxLayout()
        duration_labels_layout.setSpacing(10)
        short_label = QLabel(self.tr('duration_short'))
        short_label.setObjectName("difficulty_label")
        medium_duration_label = QLabel(self.tr('duration_medium'))
        medium_duration_label.setObjectName("difficulty_label")
        medium_duration_label.setAlignment(Qt.AlignCenter)
        long_label = QLabel(self.tr('duration_long'))
        long_label.setObjectName("difficulty_label")
        long_label.setAlignment(Qt.AlignRight)
        duration_labels_layout.addWidget(short_label)
        duration_labels_layout.addWidget(medium_duration_label)
        duration_labels_layout.addWidget(long_label)
        duration_group_layout.addLayout(duration_labels_layout)
        self.duration_description = QLabel("")
        self.duration_description.setStyleSheet("color: #4A5568; font-size: 13px; font-style: italic; padding: 8px 0; background: transparent;")
        duration_group_layout.addWidget(self.duration_description)
        def update_duration_description():
            seconds = self.duration_slider.value()
            if seconds < 60:
                self.duration_description.setText(self.tr('duration_desc_short', seconds=seconds))
            elif seconds < 300:
                self.duration_description.setText(self.tr('duration_desc_min', minutes=seconds//60))
            elif seconds < 900:
                self.duration_description.setText(self.tr('duration_desc_short_exam', minutes=seconds//60))
            elif seconds < 1800:
                self.duration_description.setText(self.tr('duration_desc_moderate', minutes=seconds//60))
            elif seconds < 2700:
                self.duration_description.setText(self.tr('duration_desc_comprehensive', minutes=seconds//60))
            elif seconds < 3600:
                self.duration_description.setText(self.tr('duration_desc_extended', minutes=seconds//60))
            else:
                self.duration_description.setText(self.tr('duration_desc_full'))
        self.duration_slider.valueChanged.connect(update_duration_description)
        update_duration_description()
        form_layout.addRow(duration_group)
        
        main_layout.addWidget(form_widget)
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(15)
        buttons_layout.setContentsMargins(0, 10, 0, 0)
        cancel_btn = QPushButton(self.tr('cancel_exam_btn'))
        cancel_btn.setObjectName("cancelBtn")
        cancel_btn.setFixedHeight(50)
        cancel_btn.clicked.connect(self.reject)
        self.start_btn = QPushButton(self.tr('start_exam_btn'))
        self.start_btn.setObjectName("startBtn")
        self.start_btn.setFixedHeight(55)
        self.start_btn.clicked.connect(self.start_exam)
        buttons_layout.addWidget(cancel_btn)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.start_btn)
        main_layout.addLayout(buttons_layout)
    
    def tr(self, key, **kwargs):
        return self.parent_window.tr(key, **kwargs) if self.parent_window else key
    
    def start_exam(self):
        self.accept()
        self.hide()
    
    def get_exam_settings(self):
        difficulty_value = self.difficulty_slider.value()
        difficulty_percentage = (difficulty_value - 1) * 25
        return {
            "difficulty": difficulty_percentage,
            "duration": self.duration_slider.value() // 60,
            "academic_level": "General",
            "subject": "General"
        }


class TeacherWindow(QMainWindow):
    # Signals for thread-safe communication
    auth_failed = Signal()
    results_received = Signal(dict)
    exam_started = Signal()
    error_occurred = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.server_socket = None
        self.encryption_key = None
        self.cipher = None
        self.message_timestamps = deque()
        self.connection_secure = False
        self.session_id = None
        self.last_activity = time.time()
        self.results_window = None
        self.analytics_widget = None
        self.analytics_container = None
        self.teacher_difficulty = None
        self.progress_dialog = None
        
        self._stop_event = asyncio.Event()
        self._ws_thread = None
        
        # Language
        self.current_language = 'en'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[logging.FileHandler('teacher_client.log'), logging.StreamHandler()]
        )
        self.logger = logging.getLogger('teacher_client')
        
        # Connect signals to slots
        self.results_received.connect(self._on_results_received)
        self.exam_started.connect(self._on_exam_started)
        self.error_occurred.connect(self._on_error_occurred)
        
        self.initUI()
        self.connect_to_server()
        self.setup_styles()
        self.setup_notifications()
        self.update_all_texts()
    
    # ========== TRANSLATION ==========
    def tr(self, key, **kwargs):
        text = TRANSLATIONS[self.current_language].get(key, key)
        if kwargs:
            try:
                return text.format(**kwargs)
            except:
                return text
        return text
    
    def toggle_language(self):
        self.current_language = 'ko' if self.current_language == 'en' else 'en'
        self.lang_btn.setText(self.tr('language_toggle'))
        self.update_all_texts()
        self.update_preview()
    
    def update_all_texts(self):
        self.setWindowTitle(self.tr('window_title', room=ROOM_ID))
        self.status_label.setText(self.tr('status_connecting'))
        self.preview_group.setTitle(self.tr('quiz_preview_group'))
        self.pen_btn.setToolTip(self.tr('add_question_tooltip'))
        self.clear_btn.setToolTip(self.tr('clear_questions_tooltip'))
        self.analytics_btn.setToolTip(self.tr('analytics_tooltip'))
        self.start_btn.setToolTip(self.tr('start_exam_tooltip'))
        self.ai_btn.setToolTip(self.tr('ai_tooltip'))
        if self.analytics_widget:
            self.analytics_widget.update()
    
    # ========== SLOTS FOR SIGNALS ==========
    
    def _on_results_received(self, results_data):
        try:
            self.display_student_results(results_data)
            if self.analytics_widget:
                self.analytics_widget.load_results(self.student_results)
                if self.teacher_difficulty is not None:
                    self.analytics_widget.set_teacher_difficulty(self.teacher_difficulty)
        except Exception as e:
            self.logger.error(f"Error displaying results: {e}")
            QMessageBox.warning(self, "Error", f"Failed to display results: {str(e)}")
    
    def _on_exam_started(self):
        QMessageBox.information(self, "Success", "Exam started successfully")
        self.show_notification(self.tr('notif_exam_started'), self.tr('notif_exam_sent'))
    
    def _on_error_occurred(self, error_msg):
        QMessageBox.warning(self, "Error", error_msg)
        self.show_notification(self.tr('notif_error'), error_msg)

    # ========== UI SETUP ==========
    
    def setup_notifications(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(QIcon.fromTheme("dialog-information"))
        tray_menu = QMenu()
        self.notification_action = tray_menu.addAction("0 notifications")
        self.notification_action.setEnabled(False)
        tray_menu.addSeparator()
        show_action = tray_menu.addAction("Show")
        show_action.triggered.connect(self.show_normal)
        exit_action = tray_menu.addAction("Exit")
        exit_action.triggered.connect(self.close)
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

    def show_notification(self, title, message):
        def _show():
            try:
                if hasattr(self, 'tray_icon') and self.tray_icon:
                    self.tray_icon.showMessage(title, message, QSystemTrayIcon.Information, 3000)
            except Exception as e:
                self.logger.error(f"Error showing notification: {e}")
        QTimer.singleShot(0, _show)

    def show_normal(self):
        self.show()
        self.setWindowState(self.windowState() & ~Qt.WindowMinimized | Qt.WindowActive)
        self.activateWindow()

    def setup_styles(self):
        self.setStyleSheet("""
            * { font-family: 'Segoe UI'; color: #2D3748; }
            QMainWindow { background-color: #F7FAFC; }
            QGroupBox { border: 1px solid #E2E8F0; border-radius: 12px; margin-top: 16px; padding: 16px; background: white; }
            QGroupBox::title { subcontrol-origin: margin; left: 8px; color: #2D3748; font-weight: 600; font-size: 16px; }
            QPushButton { background: #4299E1; color: white; padding: 12px 24px; border-radius: 8px; border: none; font-weight: 600; min-width: 120px; }
            QPushButton:hover { background: #3182CE; }
            QLineEdit, QTextEdit, QListWidget, QSpinBox { border: 1px solid #E2E8F0; border-radius: 8px; padding: 12px; font-size: 14px; background: white; }
            QLabel { color: #718096; font-size: 14px; }
        """)

    def initUI(self):
        self.setWindowTitle(self.tr('window_title', room=ROOM_ID))
        self.setGeometry(100, 100, 1200, 800)
        
        # Create central widget and main layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(5)
        main_widget.setLayout(main_layout)
        
        # === TOP BAR WITH LANGUAGE TOGGLE ===
        top_bar = QWidget()
        top_bar.setStyleSheet("QWidget { background: transparent; }")
        top_layout = QHBoxLayout()
        top_layout.setContentsMargins(0, 0, 0, 0)
        top_layout.setSpacing(10)
        
        # Status label on the left
        self.status_label = QLabel(self.tr('status_connecting'))
        self.status_label.setStyleSheet("font-size: 12px; color: #4A5568; padding: 4px 0;")
        
        # Spacer to push language button to the right
        top_layout.addWidget(self.status_label)
        top_layout.addStretch()
        
        # Language toggle button on the right
        self.lang_btn = QPushButton(self.tr('language_toggle'))
        self.lang_btn.setFixedSize(60, 30)
        self.lang_btn.setStyleSheet("""
            QPushButton { 
                background: #FFFFFF; 
                color: #4299E1; 
                border: 1px solid #CBD5E0; 
                border-radius: 6px; 
                font-weight: bold; 
                font-size: 11px;
                padding: 4px 8px;
            }
            QPushButton:hover { 
                background: #EDF2F7; 
                border-color: #4299E1; 
            }
        """)
        self.lang_btn.clicked.connect(self.toggle_language)
        top_layout.addWidget(self.lang_btn)
        
        top_bar.setLayout(top_layout)
        main_layout.addWidget(top_bar)
        
        # === STACKED WIDGET ===
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)
        
        # Preview group
        self.preview_group = QGroupBox(self.tr('quiz_preview_group'))
        preview_layout = QVBoxLayout()
        preview_container = QWidget()
        preview_container.setStyleSheet("position: relative;")
        container_layout = QVBoxLayout()
        container_layout.setContentsMargins(0, 0, 0, 0)
        self.preview_scroll = QScrollArea()
        self.preview_scroll.setWidgetResizable(True)
        self.preview_content = QWidget()
        self.preview_content_layout = QVBoxLayout()
        self.preview_content.setLayout(self.preview_content_layout)
        self.preview_scroll.setWidget(self.preview_content)
        container_layout.addWidget(self.preview_scroll)
        preview_container.setLayout(container_layout)
        preview_layout.addWidget(preview_container)
        self.preview_group.setLayout(preview_layout)
        
        # Floating buttons - White background with gray border, blue SVG
        self.pen_btn = QPushButton(preview_container)
        self.pen_btn.setFixedSize(60, 60)
        self.pen_btn.setIcon(svg_to_icon(PEN_SVG, 28))
        self.pen_btn.setIconSize(QSize(28, 28))
        self.pen_btn.setStyleSheet("""
            QPushButton { 
                background: #FFFFFF; 
                border: 1px solid #CBD5E0; 
                border-radius: 30px; 
            } 
            QPushButton:hover { 
                background: #EDF2F7; 
                border-color: #4299E1; 
            }
        """)
        self.pen_btn.clicked.connect(self.add_question)
        self.pen_btn.setToolTip(self.tr('add_question_tooltip'))
        
        self.clear_btn = QPushButton(preview_container)
        self.clear_btn.setFixedSize(60, 60)
        self.clear_btn.setIcon(svg_to_icon(TRASH_SVG, 28))
        self.clear_btn.setIconSize(QSize(28, 28))
        self.clear_btn.setStyleSheet("""
            QPushButton { 
                background: #FFFFFF; 
                border: 1px solid #CBD5E0; 
                border-radius: 30px; 
            } 
            QPushButton:hover { 
                background: #EDF2F7; 
                border-color: #4299E1; 
            }
        """)
        self.clear_btn.clicked.connect(self.clear_questions)
        self.clear_btn.setToolTip(self.tr('clear_questions_tooltip'))
        
        self.analytics_btn = QPushButton(preview_container)
        self.analytics_btn.setFixedSize(60, 60)
        self.analytics_btn.setIcon(svg_to_icon(ANALYSIS_SVG, 28))
        self.analytics_btn.setIconSize(QSize(28, 28))
        self.analytics_btn.setStyleSheet("""
            QPushButton { 
                background: #FFFFFF; 
                border: 1px solid #CBD5E0; 
                border-radius: 30px; 
            } 
            QPushButton:hover { 
                background: #EDF2F7; 
                border-color: #4299E1; 
            }
        """)
        self.analytics_btn.clicked.connect(self.show_analytics_dropdown)
        self.analytics_btn.setToolTip(self.tr('analytics_tooltip'))
        
        self.start_btn = QPushButton(preview_container)
        self.start_btn.setFixedSize(60, 60)
        self.start_btn.setIcon(svg_to_icon(PLAY_SVG, 28))
        self.start_btn.setIconSize(QSize(28, 28))
        self.start_btn.setStyleSheet("""
            QPushButton { 
                background: #FFFFFF; 
                border: 1px solid #CBD5E0; 
                border-radius: 30px; 
            } 
            QPushButton:hover { 
                background: #EDF2F7; 
                border-color: #4299E1; 
            }
        """)
        self.start_btn.clicked.connect(self.show_exam_settings_window)
        self.start_btn.setToolTip(self.tr('start_exam_tooltip'))

        self.ai_btn = QPushButton(preview_container)
        self.ai_btn.setFixedSize(60, 60)
        self.ai_btn.setIcon(svg_to_icon(AI_SVG, 28))
        self.ai_btn.setIconSize(QSize(28, 28))
        self.ai_btn.setStyleSheet("""
            QPushButton { 
                background: #FFFFFF; 
                border: 1px solid #CBD5E0; 
                border-radius: 30px; 
            } 
            QPushButton:hover { 
                background: #EDF2F7; 
                border-color: #4299E1; 
            }
        """)
        self.ai_btn.clicked.connect(self.show_ai_coming_soon)
        self.ai_btn.setToolTip(self.tr('ai_tooltip'))
        
        # Raise all buttons to front
        self.pen_btn.raise_()
        self.clear_btn.raise_()
        self.analytics_btn.raise_()
        self.start_btn.raise_()
        self.ai_btn.raise_()
        
        self.questions_list = QListWidget()
        self.questions_list.setVisible(False)
        self.stacked_widget.addWidget(self.preview_group)
        
        # Analytics container
        self.analytics_container = QWidget()
        analytics_layout = QVBoxLayout()
        self.analytics_container.setLayout(analytics_layout)
        back_btn = QPushButton(self.tr('back_to_preview'))
        back_btn.setFixedHeight(40)
        back_btn.setStyleSheet("QPushButton { background: transparent; color: #2D3748; text-align: left; padding-left: 20px; border: none; } QPushButton:hover { background: rgba(66, 153, 225, 0.12); }")
        back_btn.clicked.connect(self.hide_analytics_dropdown)
        analytics_layout.addWidget(back_btn)
        self.analytics_widget = None
        analytics_layout.addStretch()
        self.stacked_widget.addWidget(self.analytics_container)
        self.stacked_widget.setCurrentIndex(0)
        
        self.student_results = []
        self.results_window = None
        self.exam_settings_window = None
        
        self.position_buttons()
        self.update_preview()

    def position_buttons(self):
        if hasattr(self, 'preview_scroll'):
            scroll_rect = self.preview_scroll.geometry()
            btn_size = 60
            spacing = 10
            margin_right = 25
            margin_bottom = 25
            pen_x = scroll_rect.width() - btn_size - margin_right
            pen_y = scroll_rect.height() - btn_size - margin_bottom
            self.pen_btn.move(pen_x, pen_y)
            self.pen_btn.raise_()
            
            start_y = pen_y - btn_size - spacing
            self.start_btn.move(pen_x, start_y)
            self.start_btn.raise_()
            
            analytics_y = start_y - btn_size - spacing
            self.analytics_btn.move(pen_x, analytics_y)
            self.analytics_btn.raise_()
            
            clear_y = analytics_y - btn_size - spacing
            self.clear_btn.move(pen_x, clear_y)
            self.clear_btn.raise_()
            
            ai_y = clear_y - btn_size - spacing
            self.ai_btn.move(pen_x, ai_y)
            self.ai_btn.raise_()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        QTimer.singleShot(10, self.position_buttons)

    def show_ai_coming_soon(self):
        QMessageBox.information(
            self, 
            self.tr('msg_coming_soon'), 
            "🚀 AI Quiz Generation is coming soon!\n\n"
            "We're working hard to bring you this feature.\n"
            "In the meantime, you can create quizzes manually\n"
            "using the 'Add Question' button."
        )

    def show_analytics_dropdown(self):
        if not self.analytics_widget:
            self.analytics_widget = AnalyticsWidget(self.student_results, self.teacher_difficulty, self)
            while self.analytics_container.layout().count() > 1:
                item = self.analytics_container.layout().takeAt(1)
                if item.widget():
                    item.widget().deleteLater()
            self.analytics_container.layout().addWidget(self.analytics_widget)
        else:
            self.analytics_widget.load_results(self.student_results)
            if self.teacher_difficulty is not None:
                self.analytics_widget.set_teacher_difficulty(self.teacher_difficulty)
        self.stacked_widget.setCurrentIndex(1)
    
    def hide_analytics_dropdown(self):
        self.stacked_widget.setCurrentIndex(0)

    # ========== WEBSOCKET CONNECTION ==========
    
    def connect_to_server(self):
        try:
            Thread(target=self.run_websocket_client, daemon=True).start()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to connect to server: {str(e)}")
            self.show_notification(self.tr('notif_error'), f"Failed to connect: {str(e)}")
    
    def run_websocket_client(self):
        self._ws_thread = threading.current_thread()
        asyncio.run(self.websocket_client())
    
    async def websocket_client(self):
        max_retries = MAX_RECONNECT_ATTEMPTS
        retry_count = 0
        self.logger.info(f"Attempting to connect to server as teacher for room '{ROOM_ID}'")
        while retry_count < max_retries:
            if self._stop_event.is_set():
                self.logger.info("Shutdown requested while trying to connect, aborting")
                return
            try:
                ssl_context = ssl.create_default_context()
                ssl_context.check_hostname = False
                ssl_context.verify_mode = ssl.CERT_NONE
                ssl_context.minimum_version = ssl.TLSVersion.TLSv1_2
                ssl_context.set_ciphers('ECDHE+AESGCM:ECDHE+CHACHA20:DHE+AESGCM:DHE+CHACHA20:!aNULL:!MD5:!DSS')
                base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                ssl_dir = os.path.join(base_dir, 'account-server', 'ssl')
                cert_path = os.path.join(ssl_dir, 'server.crt')
                key_path = os.path.join(ssl_dir, 'server.key')
                if os.path.isfile(cert_path) and os.path.isfile(key_path):
                    ssl_context.load_cert_chain(cert_path, key_path)
                server_host = "127.0.0.1"
                if server_host not in ALLOWED_HOSTS:
                    raise Exception(f"Server host {server_host} not in allowed hosts")
                self.websocket = await asyncio.wait_for(
                    websockets.connect(
                        f"wss://{server_host}:{port}",
                        ssl=ssl_context,
                        ping_interval=20,
                        ping_timeout=10,
                        max_size=MAX_MESSAGE_SIZE,
                        origin=f"https://{server_host}"
                    ), timeout=10.0
                )
                self.logger.info("WebSocket connection established")
                self.show_notification(self.tr('notif_connection'), self.tr('notif_connected'))
                connection_data = {"type": "teacher", "room_id": ROOM_ID, "token": TOKEN}
                if not connection_data["room_id"]:
                    raise Exception("Invalid room ID")
                connection_message = json.dumps(connection_data).encode('utf-8')
                if len(connection_message) > MAX_MESSAGE_SIZE:
                    raise Exception("Connection message too large")
                await self.websocket.send(connection_message)
                encrypted_key = await asyncio.wait_for(self.websocket.recv(), timeout=5.0)
                try:
                    self.encryption_key = encrypted_key
                    self.cipher = Fernet(self.encryption_key)
                    self.connection_secure = True
                    self.logger.info("Secure encryption established")
                except Exception as e:
                    raise Exception("Failed to establish secure connection")
                confirmation = await asyncio.wait_for(self.websocket.recv(), timeout=5.0)
                try:
                    decrypted_confirmation = self.cipher.decrypt(confirmation).decode('utf-8')
                    confirm_data = json.loads(decrypted_confirmation)
                except Exception as e:
                    raise Exception("Invalid server response")
                if confirm_data.get('status') == 'connected':
                    self.session_id = confirm_data.get('session_id')
                    self.last_activity = time.time()
                    self.logger.info(f"Teacher connected successfully with session: {self.session_id}")
                    self.status_label.setText(self.tr('status_connected'))
                    break
                else:
                    raise Exception("Server did not confirm connection")
            except asyncio.TimeoutError:
                retry_count += 1
                error_msg = f"Connection timeout (attempt {retry_count}/{max_retries})"
                self.logger.warning(error_msg)
                self.status_label.setText(error_msg)
                if retry_count >= max_retries:
                    self.error_occurred.emit("Failed to connect to server after multiple attempts")
                    self.auth_failed.emit()
                    return
                await asyncio.sleep(2 ** retry_count)
                continue
            except websockets.exceptions.InvalidStatusCode as e:
                retry_count += 1
                self.logger.error(f"Authentication failed (attempt {retry_count}/{max_retries}): Invalid token")
                self.status_label.setText("Authentication failed")
                if retry_count >= max_retries:
                    self.error_occurred.emit("Your session has expired. Please log in again.")
                    self.auth_failed.emit()
                    return
                await asyncio.sleep(2 ** retry_count)
                continue
            except Exception as e:
                retry_count += 1
                self.logger.error(f"Connection error (attempt {retry_count}/{max_retries}): {str(e)}")
                self.status_label.setText("Connection failed")
                if retry_count >= max_retries:
                    self.error_occurred.emit("Failed to establish secure connection to server")
                    self.auth_failed.emit()
                    return
                await asyncio.sleep(2 ** retry_count)
                continue
        
        try:
            async for encrypted_message in self.websocket:
                if self._stop_event.is_set():
                    break
                try:
                    self.last_activity = time.time()
                    if len(encrypted_message) > MAX_MESSAGE_SIZE:
                        self.logger.warning("Received oversized message from server")
                        continue
                    decrypted = self.cipher.decrypt(encrypted_message).decode('utf-8')
                    response = json.loads(decrypted)
                    if not isinstance(response, dict):
                        self.logger.warning("Invalid server response format")
                        continue
                    self.handle_server_response(response)
                except Exception as decrypt_error:
                    self.logger.error(f"Message processing error: {decrypt_error}")
                    self.show_notification(self.tr('notif_error'), "Failed to process server message")
        except (websockets.exceptions.ConnectionClosed, ConnectionResetError, OSError, BrokenPipeError) as e:
            if not self._stop_event.is_set():
                self.logger.warning(f"Connection lost: {e}")
                self.connection_secure = False
                self.status_label.setText(self.tr('status_connection_lost'))
                QTimer.singleShot(0, lambda: self.show_notification(self.tr('notif_connection'), self.tr('notif_connection_lost')))
                await self.attempt_reconnect()
        except Exception as e:
            if not self._stop_event.is_set():
                self.logger.error(f"WebSocket error: {e}")
                self.connection_secure = False
                self.status_label.setText(self.tr('status_connection_error'))
                QTimer.singleShot(0, lambda: self.show_notification(self.tr('notif_error'), self.tr('notif_websocket_error')))
        finally:
            await self._cleanup()

    async def _cleanup(self):
        if hasattr(self, 'websocket') and self.websocket:
            try:
                await self.websocket.close()
                self.logger.info("WebSocket closed during cleanup")
            except Exception as e:
                self.logger.error(f"Error closing WebSocket: {e}")
        self.connection_secure = False

    # ========== VALIDATION METHODS ==========
    
    def validate_question_data(self, question_data):
        try:
            data = json.loads(question_data)
            if not isinstance(data, dict):
                return False
            required_fields = ['question', 'answer_type', 'answers']
            if not all(field in data for field in required_fields):
                return False
            if not (1 <= len(data['question'])) <= 1000:
                return False
            if data['answer_type'] not in ["Multiple Choice", "Text Answer"]:
                return False
            if not isinstance(data['answers'], list):
                return False
            return True
        except:
            return False

    def validate_server_response(self, response):
        try:
            if not isinstance(response, dict):
                return False, "Invalid response format"
            if 'student_name' in response:
                student_name = response.get('student_name')
                if not isinstance(student_name, str) or len(student_name) > 100:
                    return False, "Invalid student name"
            if 'action' in response:
                action = response.get('action')
                allowed_actions = ['exam_results', 'exam_end', 'student_count_update', 'student_submission']
                if action not in allowed_actions:
                    return False, f"Unknown action: {action}"
            return True, "Valid response"
        except Exception as e:
            return False, f"Validation error: {e}"

    # ========== HANDLE SERVER RESPONSES ==========
    
    def handle_server_response(self, response):
        try:
            is_valid, error_msg = self.validate_server_response(response)
            if not is_valid:
                self.logger.warning(f"Invalid server response: {error_msg}")
                return
                
            if response.get('action') == 'student_submission' or 'student_name' in response:
                self.logger.info(f"Received student results from: {response.get('student_name')}")
                self.results_received.emit(response)
                difficulty = response.get('difficulty_rating', 'N/A')
                QTimer.singleShot(0, lambda: self.show_notification(
                    self.tr('notif_new_submission'), 
                    self.tr('notif_submission_detail', name=response.get('student_name'), difficulty=difficulty)
                ))
                
            elif response.get('action') == 'exam_results':
                self.logger.info("Received exam results")
                detailed_results = response.get('detailed_results', [])
                if detailed_results:
                    QTimer.singleShot(0, lambda: self._update_results_from_list(detailed_results))
                else:
                    QTimer.singleShot(0, lambda: self.display_exam_results(response.get('results', {})))
                QTimer.singleShot(0, lambda: self.show_notification(self.tr('notif_results_updated'), "Exam results have been updated"))
                
            elif response.get('action') == 'exam_end':
                self.logger.info("Exam ended")
                detailed_results = response.get('detailed_results', [])
                if detailed_results:
                    QTimer.singleShot(0, lambda: self._update_results_from_list(detailed_results))
                else:
                    QTimer.singleShot(0, lambda: self.display_exam_summary(response.get('scores', {})))
                QTimer.singleShot(0, lambda: self.show_notification(self.tr('notif_exam_ended'), "The exam has officially ended"))
                
            elif response.get('action') == 'student_count_update':
                count = response.get('count', 0)
                if isinstance(count, int) and 0 <= count <= 1000:
                    QTimer.singleShot(0, lambda: self.status_label.setText(self.tr('status_students_online', count=count)))
                    
            elif response.get('error'):
                error_msg = response.get('error', 'Unknown error')
                self.logger.error(f"Server error: {error_msg}")
                QTimer.singleShot(0, lambda: QMessageBox.warning(self, "Server Error", "An error occurred on the server"))
                
        except Exception as e:
            self.logger.error(f"Error handling server response: {e}")
            QTimer.singleShot(0, lambda: self.show_notification(self.tr('notif_error'), "Failed to handle server response"))

    # ========== UPDATE METHODS ==========
    
    def _update_results_from_list(self, detailed_results):
        try:
            for result in detailed_results:
                student_name = result.get('student_name', 'Unknown')
                total_score = result.get('total_score', 0)
                max_score = result.get('max_score', 100)
                difficulty_rating = result.get('difficulty_rating', 3)
                result_data = {
                    'student_name': student_name,
                    'total_score': total_score,
                    'max_score': max_score,
                    'answers': result.get('answers', []),
                    'timestamp': result.get('timestamp', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                    'completed': result.get('completed', True),
                    'time_taken': result.get('time_taken', 'N/A'),
                    'difficulty_rating': difficulty_rating,
                    'percentage': (total_score / max_score * 100) if max_score > 0 else 0
                }
                existing_idx = next((i for i, r in enumerate(self.student_results) if r['student_name'] == student_name), None)
                if existing_idx is not None:
                    self.student_results[existing_idx] = result_data
                else:
                    self.student_results.append(result_data)
            self.update_analytics_dashboard()
        except Exception as e:
            self.logger.error(f"Error updating results from list: {e}")

    def display_student_results(self, results):
        student_name = results.get('student_name', 'Unknown')
        total_score = results.get('score', 0)
        max_score = results.get('max_score', 1)
        difficulty_rating = results.get('difficulty_rating', 'N/A')
        percentage = (total_score / max_score * 100) if max_score > 0 else 0
        
        raw_answers = results.get('answers', [])
        formatted_answers = []
        if isinstance(raw_answers, list):
            for answer in raw_answers:
                if isinstance(answer, dict):
                    if 'correct' in answer or 'is_correct' in answer:
                        formatted_answers.append({'correct': answer.get('correct', answer.get('is_correct', False))})
                    else:
                        formatted_answers.append({'correct': False})
        
        try:
            if not isinstance(total_score, (int, float)) or total_score < 0:
                total_score = 0
            if not isinstance(max_score, (int, float)) or max_score <= 0:
                max_score = 1
            if isinstance(difficulty_rating, (int, float)) and not (1 <= difficulty_rating <= 5):
                difficulty_rating = 3
        except Exception as e:
            self.logger.error(f"Error validating result data: {e}")
            total_score, max_score, difficulty_rating = 0, 1, 3
        
        result_data = {
            'student_name': student_name,
            'total_score': total_score,
            'max_score': max_score,
            'answers': formatted_answers,
            'timestamp': results.get('timestamp', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
            'completed': True,
            'time_taken': results.get('time_taken', 'N/A'),
            'difficulty_rating': difficulty_rating,
            'percentage': percentage
        }
        
        existing_idx = next((i for i, r in enumerate(self.student_results) if r['student_name'] == student_name), None)
        if existing_idx is not None:
            self.student_results[existing_idx] = result_data
        else:
            self.student_results.append(result_data)
        
        self.update_analytics_dashboard()

    def display_exam_results(self, results):
        for name, score in results.items():
            result_data = {
                'student_name': name,
                'total_score': score,
                'max_score': 100,
                'answers': [],
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'completed': True,
                'time_taken': 'N/A',
                'difficulty_rating': 3,
                'percentage': (score / 100 * 100) if score else 0
            }
            existing_idx = next((i for i, r in enumerate(self.student_results) if r['student_name'] == name), None)
            if existing_idx is not None:
                self.student_results[existing_idx].update(result_data)
            else:
                self.student_results.append(result_data)
        self.update_analytics_dashboard()

    def display_exam_summary(self, scores):
        for name, score in scores.items():
            result_data = {
                'student_name': name,
                'total_score': score,
                'max_score': 100,
                'answers': [],
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'completed': True,
                'time_taken': 'N/A',
                'difficulty_rating': 3,
                'percentage': (score / 100 * 100) if score else 0
            }
            existing_idx = next((i for i, r in enumerate(self.student_results) if r['student_name'] == name), None)
            if existing_idx is not None:
                self.student_results[existing_idx].update(result_data)
            else:
                self.student_results.append(result_data)
        self.update_analytics_dashboard()

    def update_analytics_dashboard(self):
        if self.analytics_widget:
            if self.teacher_difficulty is not None:
                self.analytics_widget.set_teacher_difficulty(self.teacher_difficulty)
            self.analytics_widget.load_results(self.student_results)
            self.analytics_widget.update()
            self.analytics_widget.repaint()

    # ========== QUESTION MANAGEMENT ==========
    
    def add_question(self):
        dialog = QuestionDialog(self)
        if dialog.exec():
            try:
                question_data = dialog.get_question_data()
                if self.validate_question_data(question_data):
                    if self.questions_list.count() >= MAX_QUESTIONS_PER_EXAM:
                        QMessageBox.warning(self, "Limit Reached", self.tr('msg_limit_reached', max=MAX_QUESTIONS_PER_EXAM))
                        return
                    self.questions_list.addItem(question_data)
                    self.update_preview()
                    self.logger.info(f"Question added successfully (total: {self.questions_list.count()})")
                    self.show_notification(self.tr('notif_question_added'), self.tr('notif_new_question_added'))
                else:
                    QMessageBox.warning(self, "Warning", self.tr('msg_invalid_question_format'))
            except ValueError as e:
                QMessageBox.warning(self, self.tr('msg_validation_error'), str(e))
            except Exception as e:
                self.logger.error(f"Error adding question: {e}")
                QMessageBox.critical(self, "Error", self.tr('msg_error_adding_question'))

    def clear_questions(self):
        reply = QMessageBox.question(self, self.tr('msg_clear_all'), self.tr('msg_clear_confirm'), QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.questions_list.clear()
            self.update_preview()
            self.show_notification(self.tr('notif_questions_cleared'), self.tr('notif_all_questions_removed'))

    def update_preview(self):
        for i in reversed(range(self.preview_content_layout.count())):
            child = self.preview_content_layout.itemAt(i).widget()
            if child:
                child.setParent(None)
        if self.questions_list.count() == 0:
            no_questions_label = QLabel(self.tr('no_questions_label'))
            no_questions_label.setStyleSheet("color: #A0AEC0; font-style: italic; padding: 20px; text-align: center;")
            self.preview_content_layout.addWidget(no_questions_label)
            return
        duration_label = QLabel(self.tr('preview_duration', count=self.questions_list.count()))
        self.preview_content_layout.addWidget(duration_label)
        self.preview_content_layout.addWidget(QLabel(""))
        for i in range(self.questions_list.count()):
            question_text = self.questions_list.item(i).text()
            try:
                question = json.loads(question_text)
                group_box = QGroupBox(f"Question {i+1} ({question['points']} points)")
                box_layout = QVBoxLayout()
                group_box.setLayout(box_layout)
                box_layout.addWidget(QLabel(f"<b>{question['question']}</b>"))
                if 'image' in question and question['image']:
                    try:
                        image_data = base64.b64decode(question['image'])
                        pixmap = QPixmap()
                        pixmap.loadFromData(image_data)
                        if not pixmap.isNull():
                            label = QLabel()
                            label.setPixmap(pixmap.scaledToWidth(300, Qt.SmoothTransformation))
                            box_layout.addWidget(label)
                    except:
                        pass
                answer_type = QLabel(f"<b>Answer Type:</b> {question['answer_type']}")
                box_layout.addWidget(answer_type)
                if question['answer_type'] == "Multiple Choice":
                    box_layout.addWidget(QLabel("<b>Options:</b>"))
                    for j, answer in enumerate(question['answers'], 1):
                        prefix = "✓" if answer['correct'] else "○"
                        option_label = QLabel(f"{prefix} {j}. {answer['option']}")
                        box_layout.addWidget(option_label)
                else:
                    box_layout.addWidget(QLabel("<b>Text Answer Field</b>"))
                self.preview_content_layout.addWidget(group_box)
                self.preview_content_layout.addSpacing(10)
            except:
                pass

    def prepare_exam_data(self):
        try:
            if hasattr(self, 'exam_settings'):
                exam_data = {
                    "duration": self.exam_settings["duration"],
                    "academic_level": self.exam_settings.get("academic_level", "General"),
                    "subject": self.exam_settings.get("subject", "General"),
                    "difficulty": self.exam_settings["difficulty"],
                    "questions": []
                }
            else:
                exam_data = {
                    "duration": 30,
                    "academic_level": "General",
                    "subject": "General",
                    "difficulty": 50,
                    "questions": []
                }
            if not (1 <= exam_data["duration"] <= 180):
                raise ValueError("Invalid exam duration")
            if not (0 <= exam_data["difficulty"] <= 100):
                raise ValueError("Invalid difficulty level")
        except Exception as e:
            self.logger.error(f"Error preparing exam data: {e}")
            QMessageBox.critical(self, "Error", f"Failed to prepare exam: {str(e)}")
            return None
        for i in range(self.questions_list.count()):
            question_text = self.questions_list.item(i).text()
            if not self.validate_question_data(question_text):
                QMessageBox.warning(self, "Warning", f"Invalid question format at position {i+1}")
                return None
            question = json.loads(question_text)
            exam_data["questions"].append(question)
        return exam_data

    def show_exam_settings_window(self):
        if self.questions_list.count() == 0:
            QMessageBox.warning(self, "Warning", self.tr('msg_no_questions'))
            return
        if not self.exam_settings_window:
            self.exam_settings_window = ExamSettingsWindow(self)
        if self.exam_settings_window.exec() == QDialog.Accepted:
            self.exam_settings = self.exam_settings_window.get_exam_settings()
            self.teacher_difficulty = self.exam_settings["difficulty"]
            if self.analytics_widget:
                self.analytics_widget.set_teacher_difficulty(self.teacher_difficulty)
            self.send_exam()

    # ========== SEND EXAM ==========
    
    def send_exam(self):
        if not self.connection_secure:
            QMessageBox.warning(self, "Connection Error", self.tr('msg_connection_error'))
            return
        if self.questions_list.count() == 0:
            QMessageBox.warning(self, "Warning", self.tr('msg_no_questions'))
            return
        if self.questions_list.count() > MAX_QUESTIONS_PER_EXAM:
            QMessageBox.warning(self, self.tr('msg_too_many_questions'), f"Maximum {MAX_QUESTIONS_PER_EXAM} questions allowed")
            return
        exam_data = self.prepare_exam_data()
        if exam_data is None:
            return
        try:
            exam_json = json.dumps(exam_data)
            if len(exam_json.encode('utf-8')) > MAX_MESSAGE_SIZE:
                QMessageBox.warning(self, "Exam Too Large", self.tr('msg_exam_too_large'))
                return
            Thread(target=self.send_exam_async, args=(exam_data,), daemon=True).start()
            self.logger.info(f"Exam sending initiated with {len(exam_data['questions'])} questions")
        except Exception as e:
            self.logger.error(f"Failed to send exam: {e}")
            QMessageBox.critical(self, "Error", self.tr('msg_failed_to_send'))

    def is_rate_limited(self, max_messages=10, window=60):
        now = time.time()
        while self.message_timestamps and self.message_timestamps[0] < now - window:
            self.message_timestamps.popleft()
        if len(self.message_timestamps) >= max_messages:
            return True
        self.message_timestamps.append(now)
        return False

    def send_exam_async(self, exam_data):
        async def send_data():
            try:
                if self.is_rate_limited(max_messages=EXAM_SEND_LIMIT, window=EXAM_WINDOW):
                    raise Exception("Too many exam attempts. Please wait.")
                if not hasattr(self, 'websocket') or not self.cipher or not self.connection_secure:
                    raise Exception("Not connected to server or connection not secure")
                if not hasattr(self.websocket, 'send'):
                    raise Exception("WebSocket connection is closed")
                exam_message = {"action": "send_quiz", "quiz_data": exam_data}
                exam_json = json.dumps(exam_message).encode('utf-8')
                if len(exam_json) > MAX_MESSAGE_SIZE:
                    raise Exception("Exam data too large")
                encrypted_data = self.cipher.encrypt(exam_json)
                await asyncio.wait_for(self.websocket.send(encrypted_data), timeout=15.0)
                self.logger.info("Exam sent successfully to server")
                self.exam_started.emit()
            except asyncio.TimeoutError:
                self.logger.error("Timeout sending exam to server")
                self.error_occurred.emit("Timeout sending exam to server")
            except websockets.exceptions.ConnectionClosed:
                self.logger.error("Connection lost while sending exam")
                self.connection_secure = False
                self.error_occurred.emit("Connection to server was lost")
            except Exception as e:
                self.logger.error(f"Error sending exam: {e}")
                self.error_occurred.emit(f"Failed to send exam: {str(e)}")
        try:
            asyncio.run(send_data())
        except Exception as e:
            self.logger.error(f"Critical error in send_exam_async: {e}")
            self.error_occurred.emit(f"Failed to send exam: {str(e)}")

    def request_results(self):
        try:
            Thread(target=self.request_results_async, daemon=True).start()
            self.show_notification(self.tr('notif_request_sent'), self.tr('notif_requested_latest'))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to request results: {str(e)}")
    
    def request_results_async(self):
        async def send_request():
            try:
                if self.is_rate_limited(max_messages=RESULT_REQUEST_LIMIT, window=RATE_WINDOW):
                    raise Exception("Too many result requests. Please wait.")
                if not hasattr(self, 'websocket') or not self.cipher:
                    raise Exception("Not connected to server")
                encrypted_data = self.cipher.encrypt(json.dumps({"action": "request_results"}).encode())
                await asyncio.wait_for(self.websocket.send(encrypted_data), timeout=5.0)
                self.logger.info("Results request sent")
            except Exception as e:
                self.logger.error(f"Error requesting results: {e}")
                QTimer.singleShot(0, lambda: QMessageBox.warning(self, "Request Error", f"Failed to request results: {str(e)}"))
        asyncio.run(send_request())

    async def attempt_reconnect(self):
        await asyncio.sleep(3)
        try:
            await self.websocket_client()
        except Exception as e:
            self.logger.error(f"Reconnection failed: {e}")
            self.status_label.setText("Reconnection failed")

    def shutdown(self, timeout=3.0):
        self.logger.info("Shutdown requested for TeacherWindow")
        self._stop_event.set()
        if self._ws_thread and self._ws_thread.is_alive():
            self._ws_thread.join(timeout)
        self.close()

    def closeEvent(self, event):
        self.logger.info("TeacherWindow closeEvent triggered")
        self._stop_event.set()
        try:
            if hasattr(self, 'websocket') and self.websocket:
                async def close_connection():
                    try:
                        await self.websocket.close()
                        self.logger.info("Teacher disconnected gracefully")
                    except Exception as e:
                        self.logger.error(f"Error closing connection: {e}")
                Thread(target=lambda: asyncio.run(close_connection()), daemon=True).start()
        except Exception as e:
            self.logger.error(f"Error in closeEvent: {e}")
        finally:
            self.connection_secure = False
            event.accept()


if __name__ == "__main__":
    if not TOKEN or not ROOM_ID:
        print("❌ ERROR: Cannot start quiz module. No valid token or room found.")
        print("Please log in first through the main application.")
        sys.exit(1)
    app = QApplication(sys.argv)
    window = TeacherWindow()
    window.show()
    sys.exit(app.exec())