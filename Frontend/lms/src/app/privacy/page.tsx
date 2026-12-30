import type { Metadata } from "next";
import { LegalPage } from "../legal/legal-page";

export const metadata: Metadata = {
  title: "Privacy Policy",
  description: "Read the 999 HUB Privacy Policy for our independent computer science learning platform.",
  alternates: { canonical: "/privacy" },
};

export default function PrivacyPolicyPage() {
  return (
    <LegalPage title="999 HUB Privacy Policy" effectiveDate="December 29, 2026" related={{ href: "/terms", label: "Terms of Use" }}>
      <h2>1. About this policy</h2>
      <p>999 HUB (https://999hubuciics.com) is an independent, individually operated educational platform for adults learning computer science. In this policy, “999 HUB,” “we,” and “our” refer to the platform and its independent operator.</p>
      <p>This Privacy Policy explains the information we collect, how we use and disclose it, and the choices available to you. It applies to the website, accounts, learning tools, automated grading, and community features.</p>
      <h2>2. Information we collect</h2>
      <p>Depending on how you use 999 HUB, we collect or process:</p>
      <ul>
        <li><strong>Account information:</strong> username, email address, password hash (for password-based accounts), account creation and sign-in information, verification status, and optional profile picture.</li>
        <li><strong>Google sign-in:</strong> if you choose Google authentication, information supplied by Google to verify and link your identity, such as your email address and Google account identifier. We do not receive your Google password.</li>
        <li><strong>Learning activity:</strong> course and lesson progress, study activity, quiz answers, scores, submitted source code, grading feedback, and related timestamps.</li>
        <li><strong>Community activity:</strong> forum posts, comments, replies, votes, bookmarks, notifications, and associated timestamps.</li>
        <li><strong>Technical and usage information:</strong> connection information such as IP addresses, browser or device information, page views, approximate location, referrers, session data, and operational or security logs, as available to us or our service providers.</li>
        <li><strong>Communications:</strong> information you voluntarily provide when requesting support, reporting content, or exercising privacy rights.</li>
      </ul>
      <p>Do not include passwords, API keys, financial information, confidential academic materials, or other sensitive information in your forum contributions, source code, or support requests.</p>
      <p>We currently provide the platform free of charge and do not collect payment card information for its use.</p>
      <h2>3. How we use information</h2>
      <p>We use information to:</p>
      <ul>
        <li>Register users, authenticate accounts, deliver verification and password recovery messages, and prevent unauthorized access.</li>
        <li>Deliver lessons, personalize progress tracking, evaluate code and quiz answers, and show results.</li>
        <li>Operate forums, community interactions, and notifications.</li>
        <li>Understand website usage and improve educational content, accessibility, and reliability.</li>
        <li>Detect abuse, investigate incidents, moderate content, and protect infrastructure.</li>
        <li>Respond to support and privacy requests, comply with applicable law, and establish or defend legitimate claims.</li>
      </ul>
      <p>Where applicable law requires a legal basis for processing, we rely on providing the requested service, legitimate interests in maintaining a safe and reliable platform, compliance with legal obligations, or consent where required.</p>
      <h2>4. Cookies, browser storage, and analytics</h2>
      <p>999 HUB uses cookies and similar browser storage for authentication, account verification, security, and preferences such as appearance and saved forum interface state. You may manage these through your browser, but blocking necessary cookies may prevent account features from working.</p>
      <p>We use Vercel Web Analytics to understand website traffic. Its standard analytics service uses a temporary request-derived identifier rather than advertising cookies and does not use a cross-site tracking identifier. Analytics may include page URLs, referrers, approximate location, device and browser categories, and event timestamps.</p>
      <p>999 HUB does not currently configure a separate response to browser Do Not Track signals. We do not sell personal information or currently use it for targeted advertising. Service providers, including Google when you use its sign-in feature, may independently collect information in accordance with their own privacy policies.</p>
      <h2>5. Who receives information</h2>
      <p>We use external service providers to deliver the platform:</p>
      <ul>
        <li>Vercel — website hosting and web analytics.</li>
        <li>Render — backend hosting and application processing.</li>
        <li>Supabase — database infrastructure.</li>
        <li>Amazon Web Services (AWS) — infrastructure used to execute and evaluate programming submissions.</li>
        <li>Resend — account verification, password recovery, and other transactional email.</li>
        <li>Google — optional Google authentication.</li>
      </ul>
      <p>These services may process information necessary for their functions, including account identifiers, technical metadata, email addresses, or submitted code where relevant. Their independent services are governed by their respective privacy policies.</p>
      <p>Authorized platform administrators may access information where reasonably necessary for support, maintenance, security, grading troubleshooting, and moderation. Information may also be disclosed when legally required or reasonably necessary to protect rights, safety, or security.</p>
      <p>We do not sell personal information. We currently do not display advertising or share personal information for targeted advertising. If advertising is introduced in the future, we will update this policy and provide any notices, choices, or consent mechanisms required by applicable law before implementing the relevant data practices.</p>
      <h2>6. Information visible to others</h2>
      <p>Your username, optional profile picture, forum posts, comments, replies, and associated timestamps may be visible to other users and, depending on the page, visitors without an account. Your community interactions may also appear in other users&#39; notifications.</p>
      <p>Do not assume that information posted to the forum is confidential. Other people may copy or retain publicly visible information outside our control.</p>
      <h2>7. Data retention</h2>
      <p>Account information, learning records, and community contributions are generally retained while an account remains active, unless deleted through available features or in response to an eligible request.</p>
      <p>Temporary grading jobs are designed to be removed after approximately seven days following completion or failure, when the cleanup worker operates. The most recent quiz result and review may remain associated with your account until replaced or deleted.</p>
      <p>We may retain limited records for a reasonable period where needed to maintain backups, ensure security, resolve disputes, prevent abuse, or comply with applicable law. Infrastructure providers may maintain separate operational logs and backups under their own retention practices.</p>
      <h2>8. Your choices and privacy requests</h2>
      <p>You can use available account settings to update your account information and profile picture, and you can reset your learning progress through the platform. Resetting learning progress does not delete your account or all associated information.</p>
      <p>You may contact us to request access to, correction of, or deletion of personal information, including your account. We may need to verify your identity before processing a request. We will handle requests in accordance with applicable law, subject to lawful retention exceptions.</p>
      <p>A self-service account deletion feature is planned. Until it is available, contact the email address below to request account deletion.</p>
      <p>Depending on where you live and the laws that apply, you may have additional rights, such as receiving a copy of your data, restricting or objecting to certain processing, withdrawing consent, or complaining to an appropriate privacy authority. Exercising these rights will not result in unlawful discrimination.</p>
      <h2>9. Security and international processing</h2>
      <p>We use reasonable safeguards, including password hashing and account verification, to protect information. No internet service can guarantee complete security. Please protect your credentials and notify us of suspected unauthorized account access.</p>
      <p>999 HUB is operated from the United States and uses cloud service providers. Information may be processed in the United States and other countries where service providers operate. Where legally required, appropriate safeguards will be used for international transfers.</p>
      <h2>10. Age requirement</h2>
      <p>999 HUB is intended for people aged 18 or older. People under 18 are not permitted to register for or use the service. If we learn that a person under 18 has created an account, we may restrict or remove the account and take appropriate steps concerning their information in accordance with applicable law.</p>
      <h2>11. Changes to this policy</h2>
      <p>We may revise this policy as features, operational practices, or legal requirements change. The effective date will be updated on this page. We will provide notice of material changes through the website or email, as appropriate, and obtain consent where legally required.</p>
      <h2>12. Contact</h2>
      <p>For privacy questions, account deletion requests, or other concerns, contact:</p>
      <p><strong>999 HUB Administration</strong><br />
        Email: <a href="mailto:rongzhiyuan0905@outlook.com">rongzhiyuan0905@outlook.com</a><br />
        Website: <a href="https://999hubuciics.com">https://999hubuciics.com</a>
      </p>
    </LegalPage>
  );
}
