# mailer — 나에게 이메일 자동 발송

Gmail SMTP + 앱 비밀번호를 사용해 **명령 한 번으로 실제 메일을 자동 전송**합니다.
(별도 서버/OAuth 없이 동작. 표준 라이브러리만 사용해서 설치할 패키지도 없음.)

## 1. 최초 1회 셋업

1. Google 계정 **2단계 인증(2FA)** 활성화
2. https://myaccount.google.com/apppasswords 에서 **앱 비밀번호**(16자리) 발급
3. 환경변수 등록 (`~/.bashrc` 나 `~/.zshrc` 에 추가하면 영구 적용):

   ```bash
   export GMAIL_ADDRESS="redfiar@gmail.com"
   export GMAIL_APP_PASSWORD="xxxx xxxx xxxx xxxx"
   ```

## 2. 사용법

```bash
# 나 자신에게 (수신자 생략 → 본인에게 발송)
python mailer/send_mail.py --subject "테스트" --body "안녕, 나야"

# 특정 수신자에게
python mailer/send_mail.py --to friend@example.com --subject "제목" --body "내용"

# 본문을 파일에서
python mailer/send_mail.py --subject "주간 메모" --body-file note.txt

# 파이프로 본문 전달
echo "오늘 할 일 3가지..." | python mailer/send_mail.py --subject "메모"
```

## 3. 자동화 예시 (매일 아침 나에게 메일)

crontab 에 등록:

```bash
# 매일 오전 8시, 나에게 리마인더 메일
0 8 * * * cd /home/user/my-brain && /usr/bin/python3 mailer/send_mail.py --subject "오늘의 브리핑" --body "좋은 아침!"
```

## 보안 메모
- 앱 비밀번호는 코드에 하드코딩하지 말고 **환경변수**로만 관리하세요.
- 앱 비밀번호는 언제든 Google 계정에서 폐기(revoke)할 수 있습니다.
