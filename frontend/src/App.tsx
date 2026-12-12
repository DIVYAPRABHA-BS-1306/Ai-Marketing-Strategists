import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { WorkspaceProvider } from "@/context/WorkspaceContext";
import { DashboardLayout } from "@/layouts/DashboardLayout";
import { BrandStrategyPage } from "@/pages/BrandStrategyPage";
import { BusinessAnalysisPage } from "@/pages/BusinessAnalysisPage";
import { CampaignPlannerPage } from "@/pages/CampaignPlannerPage";
import { CompetitorIntelligencePage } from "@/pages/CompetitorIntelligencePage";
import { ContentCalendarPage } from "@/pages/ContentCalendarPage";
import { CustomerPersonasPage } from "@/pages/CustomerPersonasPage";
import { GrowthOpportunitiesPage } from "@/pages/GrowthOpportunitiesPage";
import { MarketingGapsPage } from "@/pages/MarketingGapsPage";
import { OnboardingPage } from "@/pages/OnboardingPage";
import { OverviewPage } from "@/pages/OverviewPage";
import { ReportsPage } from "@/pages/ReportsPage";
import { SeoIntelligencePage } from "@/pages/SeoIntelligencePage";
import { SettingsPage } from "@/pages/SettingsPage";
import { SocialMediaStrategyPage } from "@/pages/SocialMediaStrategyPage";
import { StrategyEvaluationPage } from "@/pages/StrategyEvaluationPage";
import { SwotAnalysisPage } from "@/pages/SwotAnalysisPage";
import { TwoBusinessComparisonPage } from "@/pages/TwoBusinessComparisonPage";

export default function App() {
  return (
    <BrowserRouter>
      <WorkspaceProvider>
        <DashboardLayout>
          <Routes>
            <Route path="/" element={<OverviewPage />} />
            <Route path="/onboarding" element={<OnboardingPage />} />
            <Route path="/business-analysis" element={<BusinessAnalysisPage />} />
            <Route path="/competitor-intelligence" element={<CompetitorIntelligencePage />} />
            <Route path="/two-business-compare" element={<TwoBusinessComparisonPage />} />
            <Route path="/brand-strategy" element={<BrandStrategyPage />} />
            <Route path="/swot-analysis" element={<SwotAnalysisPage />} />
            <Route path="/marketing-gaps" element={<MarketingGapsPage />} />
            <Route path="/customer-personas" element={<CustomerPersonasPage />} />
            <Route path="/growth-opportunities" element={<GrowthOpportunitiesPage />} />
            <Route path="/social-media-strategy" element={<SocialMediaStrategyPage />} />
            <Route path="/content-calendar" element={<ContentCalendarPage />} />
            <Route path="/seo-intelligence" element={<SeoIntelligencePage />} />
            <Route path="/campaign-planner" element={<CampaignPlannerPage />} />
            <Route path="/strategy-evaluation" element={<StrategyEvaluationPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </DashboardLayout>
      </WorkspaceProvider>
    </BrowserRouter>
  );
}
