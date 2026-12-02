import os
from dataset import JOB_APPLICATIONS, validate_and_report

POLICIES = {
    "01_job_application_eligibility.md": (
        "Candidates applying on Naukri.com employer portals must hold a recognized bachelor's degree or equivalent domain certification. "
        "Applicants rejected for the exact same requisition ID must complete a mandatory 90-day cooling-off period before reapplying. "
        "Valid work authorization in India and an updated PDF or DOCX resume under 5 MB are required for submission. "
        "Profiles missing verified phone numbers or core skill tags are automatically filtered out before recruiter review."
    ),
    "02_interview_scheduling_process.md": (
        "When an application moves from Screening to Interview Scheduled, an automated invite with three time slots is sent within 48 business hours. "
        "Candidates must confirm or request a reschedule at least 24 hours before the scheduled slot on their Naukri.com dashboard. "
        "Engineering and analytics roles include two technical assessment rounds followed by a final hiring-manager interview. "
        "Unexcused no-shows result in immediate closure of the active application."
    ),
    "03_offer_negotiation_policy.md": (
        "Compensation offers are benchmarked against internal role bands, verified prior CTC, and city market medians. "
        "Candidates may submit one formal counter-offer request within 3 business days of receiving a provisional offer letter. "
        "Any salary revision exceeding 15 percent above the initial approved band requires Finance and HR Business Partner sign-off. "
        "Revised offer letters remain valid for 5 calendar days before expiring automatically."
    ),
    "04_background_verification_process.md": (
        "Mandatory third-party background verification (BGV) is initiated within 24 hours of offer acceptance. "
        "Checks cover highest educational degree, last two employment tenures, criminal history screening, and permanent address verification. "
        "Candidates must upload relieving letters, pay slips, and government ID within 5 business days of receiving the BGV portal link. "
        "Any material discrepancy during BGV leads to immediate revocation of the employment offer."
    ),
    "05_notice_period_policy.md": (
        "Standard notice periods for full-time corporate roles range from 30 to 60 calendar days based on grade level. "
        "Resigning employees must complete a documented knowledge-transfer handover approved by their reporting manager. "
        "Early release or notice-period buyout is discretionary and requires written approval from the department head and HR Operations. "
        "Accrued privilege leave cannot be offset against the notice period without explicit exit-clearance approval."
    ),
    "06_referral_bonus_policy.md": (
        "Full-time employees may refer external candidates via the internal Naukri.com referral portal prior to independent application. "
        "Referral bonuses range from INR 25,000 for associate roles to INR 75,000 for senior engineering and product positions. "
        "Payouts are processed in the payroll cycle after the referred hire completes 90 days of continuous service. "
        "HR staff, hiring managers for the requisition, and referrals for intern or contract roles are ineligible."
    ),
    "07_internal_transfer_eligibility.md": (
        "Employees must complete at least 12 months in their current role with a satisfactory performance rating before requesting an internal transfer. "
        "Applicants must inform their current manager after clearing the initial HR screening for the target role. "
        "Employees on a Performance Improvement Plan (PIP) or active disciplinary review are ineligible for internal mobility. "
        "Approved internal transfers must transition within 30 calendar days of offer acceptance."
    ),
    "08_probation_period_policy.md": (
        "All newly hired full-time employees undergo a mandatory 6-month probation period from their joining date. "
        "Reporting managers conduct formal milestone evaluations at the end of month 3 and month 5. "
        "During probation, either party may end employment with a shortened 15-day written notice. "
        "Successful probation completion triggers a formal confirmation letter unlocking full leave and insurance benefits."
    ),
    "09_remote_work_eligibility.md": (
        "Eligibility for hybrid or fully remote work depends on business-unit designation and is specified on the job posting. "
        "Hybrid employees must work from their assigned base office at least 3 days per week unless granted medical accommodation. "
        "Remote employees must reside in India, maintain reliable broadband, and stay reachable during core hours from 11:00 AM to 4:00 PM IST. "
        "Relocating to another city requires written HR and tax-compliance approval at least 15 days beforehand."
    ),
    "10_diversity_hiring_guidelines.md": (
        "Recruiters must present diverse candidate shortlists across gender, neurodiversity, and career-returnee groups at screening. "
        "Structured interview panels for mid-to-senior roles must include at least one trained diverse interviewer to reduce bias. "
        "Job descriptions must use gender-neutral phrasing and evaluate verifiable skills rather than institution pedigree. "
        "Workplace and interview accommodations are granted upon request without affecting evaluation scores."
    ),
    "11_exit_interview_process.md": (
        "Every exiting employee completes a confidential 30-minute exit interview with an HR Business Partner during their final week. "
        "The structured questionnaire covers role clarity, manager feedback, compensation competitiveness, and workplace culture. "
        "Responses are anonymized and aggregated quarterly to help leadership address attrition drivers. "
        "Completing the exit interview and returning IT assets are mandatory before full-and-final settlement release."
    ),
    "12_applicant_data_retention_policy.md": (
        "Candidate resumes, test scores, and interview feedback are retained in the Naukri.com ATS for 24 months after last activity. "
        "Applicants may request verified data erasure at any time to purge their personal profile within 14 business days. "
        "Offer letters and statutory compliance records for hired staff are archived for 7 years under Indian labor and tax laws. "
        "Access to candidate records is strictly role-based and audited quarterly by Information Security."
    ),
}


def seed_all(policy_dir: str = "data/policies") -> None:
    os.makedirs(policy_dir, exist_ok=True)
    # Remove old HireFlow policy file if present
    old_file = os.path.join(policy_dir, "review_policy.md")
    if os.path.exists(old_file):
        os.remove(old_file)

    for fname, text in POLICIES.items():
        with open(os.path.join(policy_dir, fname), "w", encoding="utf-8") as f:
            f.write(text.strip() + "\n")

    print(f"Seeded {len(POLICIES)} Naukri.com policy docs in '{policy_dir}'.")
    validate_and_report(JOB_APPLICATIONS)


if __name__ == "__main__":
    seed_all()