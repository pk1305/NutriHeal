import { motion } from "framer-motion";
import { Link } from "react-router-dom";
import {
  Stethoscope,
  FileText,
  Apple,
  CalendarDays,
  Pill,
  ShieldAlert,
  ArrowRight,
  HeartPulse,
  Sparkles,
} from "lucide-react";
import { Button } from "../components/ui/button";
import FeatureCard from "../components/FeatureCard";

const features = [
  {
    icon: Stethoscope,
    title: "AI Symptom Checker",
    description: "Describe your symptoms and get instant AI-powered analysis with suggested next steps.",
    to: "/symptom-checker",
  },
  {
    icon: FileText,
    title: "Health Report Analysis",
    description: "Upload blood tests and medical reports for automated disease detection and insights.",
    to: "/reports",
  },
  {
    icon: Apple,
    title: "Nutrition & Lifestyle",
    description: "Personalized diet plans, exercise routines, and mental wellness recommendations.",
    to: "/nutrition",
  },
  {
    icon: CalendarDays,
    title: "Smart Planner",
    description: "Dynamic daily scheduler for meals, workouts, and routines that adapts to your health.",
    to: "/nutrition",
  },
  {
    icon: Pill,
    title: "Medicine Finder",
    description: "Compare medicine prices across nearby stores and find the most affordable options.",
    to: "/medicine",
  },
  {
    icon: ShieldAlert,
    title: "Emergency SOS",
    description: "One-tap emergency alert to contacts and nearby hospitals with live location sharing.",
    to: "/emergency",
  },
];

const Index = () => {
  return (
    <div className="min-h-screen">
      {/* Hero */}
      <section className="relative overflow-hidden bg-gradient-hero pt-28 pb-20 md:pt-36 md:pb-28">
        <div className="container mx-auto px-4">
          <div className="max-w-3xl mx-auto text-center">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
              className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-accent text-accent-foreground text-sm font-medium mb-6"
            >
              <Sparkles className="w-4 h-4" />
              AI-Powered Healthcare at Home
            </motion.div>

            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.1 }}
              className="text-4xl md:text-6xl font-display font-bold leading-tight mb-6 text-foreground"
            >
              Your Health,{" "}
              <span className="text-gradient-healing">Simplified</span>
            </motion.h1>

            <motion.p
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.2 }}
              className="text-lg md:text-xl text-muted-foreground mb-8 max-w-2xl mx-auto leading-relaxed"
            >
              From symptom detection to personalized nutrition — NutriHeal brings
              affordable, intelligent healthcare to your fingertips.
            </motion.p>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.3 }}
              className="flex flex-col sm:flex-row gap-4 justify-center"
            >
              <Link to="/symptom-checker">
                <Button variant="hero" size="lg" className="gap-2 text-base">
                  <HeartPulse className="w-5 h-5" />
                  Check Symptoms
                  <ArrowRight className="w-4 h-4" />
                </Button>
              </Link>
              <Link to="/reports">
                <Button variant="outline" size="lg" className="gap-2 text-base">
                  <FileText className="w-5 h-5" />
                  Upload Report
                </Button>
              </Link>
            </motion.div>
          </div>
        </div>

        {/* Decorative blobs */}
        <div className="absolute -top-24 -right-24 w-96 h-96 rounded-full bg-healing/5 blur-3xl pointer-events-none" />
        <div className="absolute -bottom-24 -left-24 w-80 h-80 rounded-full bg-healing-glow/5 blur-3xl pointer-events-none" />
      </section>

      {/* Features */}
      <section className="py-20 md:py-28">
        <div className="container mx-auto px-4">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-center mb-14"
          >
            <h2 className="text-3xl md:text-4xl font-display font-bold text-foreground mb-4">
              Everything You Need
            </h2>
            <p className="text-muted-foreground text-lg max-w-xl mx-auto">
              Comprehensive healthcare tools designed to keep you healthy and informed.
            </p>
          </motion.div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 max-w-6xl mx-auto">
            {features.map((feature, i) => (
              <Link to={feature.to} key={feature.title} className="block">
                <FeatureCard
                title={feature.title}
                description={feature.description}
                icon={feature.icon}
                delay={i * 0.1}
                />
                </Link>
              ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-16 md:py-24">
        <div className="container mx-auto px-4">
          <motion.div
            initial={{ opacity: 0, scale: 0.96 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true }}
            className="max-w-4xl mx-auto rounded-3xl bg-gradient-healing p-10 md:p-16 text-center"
          >
            <h2 className="text-3xl md:text-4xl font-display font-bold text-primary-foreground mb-4">
              Start Your Health Journey Today
            </h2>
            <p className="text-primary-foreground/80 text-lg mb-8 max-w-xl mx-auto">
              No expensive hospital visits. No confusing reports. Just smart,
              personalized healthcare—right at home.
            </p>
            <Link to="/symptom-checker">
              <Button
                size="lg"
                className="bg-card text-foreground hover:bg-card/90 gap-2 text-base font-semibold"
              >
                Get Started Free
                <ArrowRight className="w-4 h-4" />
              </Button>
            </Link>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-8">
        <div className="container mx-auto px-4 text-center text-sm text-muted-foreground">
          © {new Date().getFullYear()} NutriHeal. Making healthcare accessible for everyone.
        </div>
      </footer>
    </div>
  );
};

export default Index;
