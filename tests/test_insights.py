"""
tests/test_insights.py — validação heurística de influenciadores.
"""
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from accounts.models import User
from insights.models import InfluencerInsight
from promoters.models import PromoterProfile


def make_insight(followers, likes, rate, profile_followers=None, evidence=True):
    user = User.objects.create_user(email=f"i{followers}{likes}@t.com", full_name="I",
                                    role=User.Role.PROMOTER, password="x")
    promoter = PromoterProfile.objects.create(
        user=user, promoter_type="micro_influencer", followers_count=profile_followers)
    return InfluencerInsight.objects.create(
        promoter=promoter, platform="instagram", social_handle="@x",
        declared_followers=followers, declared_avg_likes=likes,
        declared_engagement_rate=rate,
        screenshot=SimpleUploadedFile("p.png", b"x", "image/png") if evidence else None,
    )


class TestInsightAnalysis(TestCase):
    def test_consistent_profile_is_approved_and_verified(self):
        i = make_insight(45000, 1700, "3.8", profile_followers=45000)
        self.assertEqual(i.analyze(), InfluencerInsight.Status.APPROVED)
        i.promoter.refresh_from_db()
        self.assertTrue(i.promoter.is_verified)

    def test_too_few_likes_is_suspicious(self):
        i = make_insight(50000, 100, "0.2", profile_followers=50000)
        self.assertEqual(i.analyze(), InfluencerInsight.Status.SUSPICIOUS)

    def test_declared_rate_mismatch_is_suspicious(self):
        i = make_insight(10000, 300, "12.0", profile_followers=10000)   # real = 3%
        self.assertEqual(i.analyze(), InfluencerInsight.Status.SUSPICIOUS)

    def test_followers_differ_from_profile_is_suspicious(self):
        i = make_insight(45000, 1700, "3.8", profile_followers=20000)
        self.assertEqual(i.analyze(), InfluencerInsight.Status.SUSPICIOUS)

    def test_no_evidence_is_suspicious(self):
        i = make_insight(45000, 1700, "3.8", profile_followers=45000, evidence=False)
        self.assertEqual(i.analyze(), InfluencerInsight.Status.SUSPICIOUS)
