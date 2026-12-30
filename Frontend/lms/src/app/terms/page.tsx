import type { Metadata } from "next";
import { LegalPage } from "../legal/legal-page";

export const metadata: Metadata = {
  title: "Terms of Use",
  description: "Read the 999 HUB Terms of Use for our independent computer science learning platform.",
  alternates: { canonical: "/terms" },
};

export default function TermsOfUsePage() {
  return (
    <LegalPage title="999 HUB Terms of Use" effectiveDate="December 29, 2026" related={{ href: "/privacy", label: "Privacy Policy" }}>
      <h2>1. Agreement and eligibility</h2>
      <p>999 HUB (https://999hubuciics.com) is an independent educational platform operated by an individual developer. These Terms of Use govern access to and use of the website, accounts, learning resources, automated grading, and community features.</p>
      <p>You must be at least 18 years old and legally able to agree to these terms. By accepting these terms when creating an account or otherwise agreeing to them, you agree to comply with them. If you do not agree, do not use the service.</p>
      <p>999 HUB is open to eligible learners regardless of university affiliation, subject to applicable law. Our Privacy Policy separately describes how we handle personal information.</p>
      <h2>2. Educational purpose and university non-affiliation</h2>
      <p>999 HUB provides supplementary computer science lessons, practice quizzes, code exercises, progress tracking, and community discussions.</p>
      <p>999 HUB is independently developed and is not affiliated with, sponsored by, or endorsed by the University of California, Irvine (UCI), the University of California system, or their academic departments.</p>
      <p>References to ICS 31, ICS 32, ICS 33, and other course identifiers are for educational identification and context. Materials may be informed by course topics, independent research, and AI-assisted development. They are not official university materials and may differ by instructor or academic term.</p>
      <p>Users should consult their instructors and official course resources for authoritative academic requirements. Platform scores and completion records do not constitute official grades, academic credit, qualifications, or certifications.</p>
      <h2>3. Free access and service changes</h2>
      <p>999 HUB is currently free to use. We may change, limit, suspend, or discontinue features for maintenance, security, resource constraints, or other legitimate operational reasons.</p>
      <p>We may introduce advertising or other funding methods in the future, subject to appropriate disclosure and applicable law. No charge will be imposed for a future paid service without informing you of the price and obtaining your agreement.</p>
      <h2>4. User accounts</h2>
      <p>You are responsible for providing accurate account information, safeguarding your credentials, and promptly notifying us of suspected unauthorized access.</p>
      <p>You must not impersonate others, use another person&#39;s account without authorization, or create accounts to evade restrictions or moderation decisions.</p>
      <p>You may stop using the service at any time and request deletion of your account. Our Privacy Policy describes the available process.</p>
      <h2>5. Acceptable use</h2>
      <p>You must use 999 HUB lawfully and respectfully. You may not:</p>
      <ul>
        <li>Disrupt, overload, damage, or interfere with the service or its infrastructure.</li>
        <li>Gain or attempt to gain unauthorized access to accounts, data, systems, or confidential information.</li>
        <li>Bypass authentication, rate limits, sandbox protections, or other security controls.</li>
        <li>Deploy malicious software, automated abuse, deceptive activity, spam, or unauthorized bulk scraping.</li>
        <li>Attempt to obtain confidential grading test cases or manipulate grading results.</li>
        <li>Violate applicable laws, intellectual property rights, or the privacy rights of others.</li>
      </ul>
      <p>Good-faith security reports may be sent to the contact address below. Do not access other users&#39; data, disrupt services, or conduct unauthorized security testing.</p>
      <h2>6. Automated code grading</h2>
      <p>Programming submissions are processed by automated evaluation infrastructure for educational purposes. Submit only code intended to solve the relevant exercise.</p>
      <p>You must not use the grader for malicious or unrelated workloads, unauthorized network or file access, cryptocurrency mining, resource exhaustion, or attempts to escape execution restrictions.</p>
      <p>We may apply submission quotas, execution time limits, memory limits, and other controls to maintain security and availability.</p>
      <p>Automated feedback may be incomplete or incorrect. Grading results are practice feedback and do not replace assessment by an instructor.</p>
      <h2>7. Community guidelines</h2>
      <p>Forum participants must treat others respectfully. Prohibited content and conduct include harassment, threats, discriminatory abuse, impersonation, fraud, spam, malicious links, disclosure of another person&#39;s private information without authorization, and distribution of confidential or infringing materials.</p>
      <p>We may remove content, restrict access, or take other proportionate moderation action. To report inappropriate content or challenge a moderation decision, contact the platform administrator.</p>
      <h2>8. Academic integrity</h2>
      <p>999 HUB is designed to support learning, not to facilitate cheating or plagiarism. You are responsible for complying with your institution&#39;s academic integrity policies and any restrictions on collaboration, AI assistance, or use of external resources.</p>
      <p>Do not post restricted or unreleased coursework, exams, grading materials, or solutions where you lack authorization, or represent another person&#39;s work as your own.</p>
      <h2>9. Intellectual property and user contributions</h2>
      <p>Original software, designs, branding, and educational materials created by or lawfully licensed to 999 HUB are protected by applicable intellectual property laws. Third-party names, materials, and trademarks remain subject to their respective rights.</p>
      <p>You may use platform materials for personal educational purposes. Except where permitted by applicable law or an applicable license, you may not reproduce, redistribute, sell, or present protected materials as your own without authorization.</p>
      <p>You retain any rights you hold in your original posts, comments, profile pictures, and code submissions. By submitting material, you grant 999 HUB a non-exclusive, royalty-free license to store, process, reproduce as technically necessary, evaluate, and display that material to the intended audience solely to provide, secure, and maintain the service. This does not transfer ownership of your work or authorize advertising uses.</p>
      <p>You are responsible for ensuring that you have permission to submit material. If you believe that content infringes your rights, contact us with sufficient information to identify the material and explain the concern. We may remove disputed content where appropriate.</p>
      <h2>10. Suspension and termination</h2>
      <p>We may restrict, suspend, or terminate accounts when reasonably necessary to address violations of these terms, safety concerns, abuse, security incidents, or legal obligations.</p>
      <p>Where appropriate, we may provide notice and an opportunity to seek review. Immediate action may be necessary to protect users or infrastructure.</p>
      <p>Termination or deletion may remove access to your account, contributions, and learning records. Provisions concerning intellectual property, applicable limitations of liability, and other obligations that by their nature should continue will survive termination.</p>
      <h2>11. Educational disclaimer and service availability</h2>
      <p>We aim to provide useful and accurate learning resources, but materials and AI-assisted explanations may contain mistakes, omissions, or outdated information. Users are encouraged to verify important concepts and report errors.</p>
      <p>To the extent permitted by law, 999 HUB is provided on an “as is” and “as available” basis. We do not guarantee continuous availability, error-free grading, permanent storage of learning records, compatibility with every curriculum, or particular academic results.</p>
      <p>External links and third-party services are provided for convenience or functionality; we do not control their content or independent practices.</p>
      <h2>12. Limitation of liability</h2>
      <p>To the extent permitted by applicable law, the independent operator of 999 HUB is not liable for indirect, incidental, special, or consequential losses arising from use of or inability to use the service, including loss of learning records or reliance on practice feedback.</p>
      <p>Nothing in these terms excludes liability for fraud, willful misconduct, or other liability that cannot lawfully be excluded or limited. These terms do not waive mandatory consumer protections or other rights under applicable law.</p>
      <h2>13. Changes to these terms</h2>
      <p>We may revise these terms to reflect changes in the platform, operational needs, or applicable law. We will update the effective date and communicate material changes through the website or email, as appropriate. Where required, we will obtain renewed agreement before applying updated terms.</p>
      <h2>14. Contact</h2>
      <p>For questions about these terms, reports, intellectual property concerns, or educational corrections, contact:</p>
      <p><strong>999 HUB Administration</strong><br />
        Email: <a href="mailto:rongzhiyuan0905@outlook.com">rongzhiyuan0905@outlook.com</a><br />
        Website: <a href="https://999hubuciics.com">https://999hubuciics.com</a>
      </p>
    </LegalPage>
  );
}
