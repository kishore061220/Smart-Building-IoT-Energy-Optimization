import Nav from "./components/Nav";
import Hero from "./components/Hero";
import Overview from "./components/Overview";
import Architecture from "./components/Architecture";
import InstallSteps from "./components/InstallSteps";
import PipelineTimeline from "./components/PipelineTimeline";
import OutputsTable from "./components/OutputsTable";
import IllustrativeCharts from "./components/IllustrativeCharts";
import ResearchQuestions from "./components/ResearchQuestions";
import VivaAccordion from "./components/VivaAccordion";
import Footer from "./components/Footer";

export default function App() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-200 antialiased">
      <Nav />
      <main>
        <Hero />
        <Overview />
        <Architecture />
        <InstallSteps />
        <PipelineTimeline />
        <OutputsTable />
        <IllustrativeCharts />
        <ResearchQuestions />
        <VivaAccordion />
      </main>
      <Footer />
    </div>
  );
}
