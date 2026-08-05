#!/usr/bin/env python3
"""
send_mail.py — 나 자신(또는 지정 수신자)에게 이메일을 자동 발송하는 스크립트.

Gmail SMTP + 앱 비밀번호를 사용하므로 별도 OAuth 셋업 없이 바로 전송됩니다.

사용 전 준비:
  1) Google 계정 2단계 인증(2FA) 활성화
  2) https://myaccount.google.com/apppasswords 에서 "앱 비밀번호" 발급 (16자리)
  3) 환경변수 설정:
       export GMAIL_ADDRESS="redfiar@gmail.com"
       export GMAIL_APP_PASSWORD="xxxx xxxx xxxx xxxx"   # 발급받은 앱 비밀번호

사용법:
  # 나 자신에게 보내기 (수신자 생략 시 GMAIL_ADDRESS 로 자동 발송)
  python send_mail.py --subject "테스트" --body "안녕, 나야"

  # 특정 수신자에게
  python send_mail.py --to someone@example.com --subject "제목" --body "내용"

  # 본문을 파일에서 읽기
  python send_mail.py --subject "제목" --body-file note.txt

  # 파이프로 본문 전달
  echo "오늘 할 일 3가지..." | python send_mail.py --subject "메모"
"""
import argparse
import os
import smtplib
import ssl
import sys
from email.message import EmailMessage


def load_credentials():
    address = os.environ.get("GMAIL_ADDRESS")
    password = os.environ.get("GMAIL_APP_PASSWORD")
    if not address or not password:
        sys.exit(
            "오류: 환경변수 GMAIL_ADDRESS / GMAIL_APP_PASSWORD 가 설정되지 않았습니다.\n"
            "  export GMAIL_ADDRESS=\"you@gmail.com\"\n"
            "  export GMAIL_APP_PASSWORD=\"앱비밀번호\"\n"
            "앱 비밀번호 발급: https://myaccount.google.com/apppasswords"
        )
    return address, password


def resolve_body(args):
    if args.body is not None:
        return args.body
    if args.body_file:
        with open(args.body_file, "r", encoding="utf-8") as f:
            return f.read()
    # stdin 파이프 입력 지원
    if not sys.stdin.isatty():
        data = sys.stdin.read()
        if data.strip():
            return data
    return ""


def send_email(sender, password, recipients, subject, body, html=None):
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    msg["Subject"] = subject
    msg.set_content(body or "")
    if html:
        msg.add_alternative(html, subtype="html")

    context = ssl.create_default_context()
    # SSL(465) 방식 — 방화벽에서 막히면 587 STARTTLS 로 대체 가능
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(sender, password)
        server.send_message(msg)


def main():
    parser = argparse.ArgumentParser(description="나에게(또는 지정 수신자에게) 이메일 자동 발송")
    parser.add_argument("--to", action="append", default=None,
                        help="수신자 이메일 (반복 지정 가능). 생략 시 본인에게 발송")
    parser.add_argument("--subject", default="(제목 없음)", help="메일 제목")
    parser.add_argument("--body", default=None, help="본문 텍스트")
    parser.add_argument("--body-file", default=None, help="본문을 읽어올 파일 경로")
    parser.add_argument("--html", default=None, help="HTML 본문 파일 경로(선택)")
    args = parser.parse_args()

    sender, password = load_credentials()
    recipients = args.to if args.to else [sender]  # 기본값: 나 자신
    body = resolve_body(args)

    html = None
    if args.html:
        with open(args.html, "r", encoding="utf-8") as f:
            html = f.read()

    try:
        send_email(sender, password, recipients, args.subject, body, html)
    except smtplib.SMTPAuthenticationError:
        sys.exit("인증 실패: 앱 비밀번호가 올바른지, 2단계 인증이 켜져 있는지 확인하세요.")
    except Exception as e:  # noqa: BLE001
        sys.exit(f"발송 실패: {e}")

    print(f"발송 완료 → {', '.join(recipients)}  (제목: {args.subject})")


if __name__ == "__main__":
    main()
