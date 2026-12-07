import React from 'react';
import { Link } from 'react-router-dom';
import { TrendingUp, Users, BarChart3, Shield, Zap, Target } from 'lucide-react';

const Landing: React.FC = () => {
  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="relative bg-gradient-to-br from-[#0F172A] via-[#1E293B] to-[#6C2BD9] text-white overflow-hidden">
        <div className="absolute inset-0 opacity-10">
          <div className="absolute top-20 left-10 w-72 h-72 bg-purple-500 rounded-full blur-3xl"></div>
          <div className="absolute bottom-20 right-10 w-96 h-96 bg-teal-500 rounded-full blur-3xl"></div>
        </div>
        <nav className="relative z-10 max-w-7xl mx-auto px-6 py-6 flex justify-between items-center">
          <div className="flex items-center gap-2">
            <div className="w-10 h-10 bg-gradient-to-br from-purple-500 to-teal-400 rounded-lg flex items-center justify-center">
              <Zap className="w-6 h-6 text-white" />
            </div>
            <span className="text-2xl font-bold tracking-tight">INFLUENZA</span>
          </div>
          <div className="flex gap-4">
            <Link to="/login" className="px-5 py-2 text-sm font-medium hover:text-teal-300 transition-colors">Log In</Link>
            <Link to="/register" className="px-5 py-2 bg-[#6C2BD9] hover:bg-purple-700 rounded-lg text-sm font-medium transition-colors">Sign Up</Link>
          </div>
        </nav>
        <div className="relative z-10 max-w-7xl mx-auto px-6 pt-20 pb-32 text-center">
          <div className="inline-block px-4 py-1 mb-6 bg-white/10 rounded-full text-sm font-medium text-teal-300 backdrop-blur-sm">
            AI-Powered Influencer Marketing Platform
          </div>
          <h1 className="text-5xl md:text-7xl font-extrabold mb-6 leading-tight">
            Connect. Collaborate.<br />
            <span className="bg-gradient-to-r from-teal-300 to-purple-400 bg-clip-text text-transparent">Grow.</span>
          </h1>
          <p className="text-xl text-slate-300 max-w-2xl mx-auto mb-10">
            INFLUENZA uses sentiment analysis and deep learning to predict influencer campaign performance 
            — helping brands find the right creators <em>before</em> spending their budget.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link to="/register" className="px-8 py-4 bg-[#6C2BD9] hover:bg-purple-700 rounded-xl text-lg font-semibold transition-all hover:scale-105 shadow-lg shadow-purple-900/30">
              Get Started Free
            </Link>
            <Link to="/login" className="px-8 py-4 bg-white/10 hover:bg-white/20 backdrop-blur-sm rounded-xl text-lg font-semibold transition-all border border-white/20">
              Sign In
            </Link>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-24 bg-white">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-slate-900 mb-4">Why INFLUENZA?</h2>
            <p className="text-lg text-slate-500 max-w-2xl mx-auto">
              Go beyond follower counts. Our ML pipeline analyzes sentiment and engagement patterns to predict campaign success.
            </p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            {[
              { icon: BarChart3, title: 'Sentiment & Engagement Analysis', desc: 'Two-stage ML pipeline: VADER + MLP sentiment classification followed by multi-input engagement prediction (Low/Medium/High).', color: 'from-purple-500 to-purple-600' },
              { icon: Users, title: 'Smart Influencer Discovery', desc: 'Search 35,000+ influencer profiles with filters for niche, engagement rate, sentiment, followers, and ML-predicted performance.', color: 'from-teal-500 to-teal-600' },
              { icon: Target, title: 'Campaign Matching', desc: 'AI-powered recommendations rank influencers by compatibility with your campaign requirements, budget, and target audience.', color: 'from-pink-500 to-rose-600' },
              { icon: Shield, title: 'Brand Safety', desc: 'Automatic sentiment classification flags negative audience sentiment before you commit budget to a creator.', color: 'from-blue-500 to-blue-600' },
              { icon: TrendingUp, title: 'Pre-Campaign ROI', desc: 'Predict High/Medium/Low engagement from creator text history and metadata — not just vanity metrics.', color: 'from-amber-500 to-orange-600' },
              { icon: Zap, title: 'Complete Workflow', desc: 'Campaign creation, sponsorship requests, collaboration tracking, analytics dashboards, and notification system — all in one platform.', color: 'from-green-500 to-emerald-600' },
            ].map((f, i) => (
              <div key={i} className="p-8 rounded-2xl border border-slate-100 hover:shadow-lg transition-all hover:-translate-y-1 group">
                <div className={`w-14 h-14 rounded-xl bg-gradient-to-br ${f.color} flex items-center justify-center mb-5 group-hover:scale-110 transition-transform`}>
                  <f.icon className="w-7 h-7 text-white" />
                </div>
                <h3 className="text-lg font-semibold text-slate-900 mb-2">{f.title}</h3>
                <p className="text-slate-500 text-sm leading-relaxed">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-24 bg-slate-50">
        <div className="max-w-7xl mx-auto px-6">
          <h2 className="text-3xl md:text-4xl font-bold text-slate-900 text-center mb-16">How It Works</h2>
          <div className="grid md:grid-cols-2 gap-16 items-center">
            <div className="space-y-8">
              {[
                { step: '01', title: 'For Companies', desc: 'Create campaigns, discover influencers using ML-powered filters, send sponsorship requests, and track collaboration status.' },
                { step: '02', title: 'For Influencers', desc: 'Build your profile, showcase engagement metrics, receive sponsorship requests from brands, and grow your collaborations.' },
                { step: '03', title: 'ML-Powered Matching', desc: 'Stage 1: Sentiment analysis classifies audience tone. Stage 2: Multi-input DNN predicts engagement level combining sentiment + metadata.' },
              ].map((s, i) => (
                <div key={i} className="flex gap-5">
                  <div className="text-4xl font-black text-purple-200">{s.step}</div>
                  <div>
                    <h3 className="text-lg font-semibold text-slate-900 mb-1">{s.title}</h3>
                    <p className="text-slate-500 text-sm">{s.desc}</p>
                  </div>
                </div>
              ))}
            </div>
            <div className="bg-gradient-to-br from-[#6C2BD9] to-[#14B8A6] rounded-2xl p-10 text-white">
              <h3 className="text-2xl font-bold mb-4">Datasets Used</h3>
              <ul className="space-y-3 text-sm opacity-90">
                <li className="flex items-center gap-2"><span className="w-2 h-2 bg-teal-300 rounded-full"></span> Instagram Analytics — 29,999 posts</li>
                <li className="flex items-center gap-2"><span className="w-2 h-2 bg-teal-300 rounded-full"></span> Instagram Reach — 100 posts with captions</li>
                <li className="flex items-center gap-2"><span className="w-2 h-2 bg-teal-300 rounded-full"></span> Social Media Engagement — 5,000 posts</li>
              </ul>
              <div className="mt-6 pt-6 border-t border-white/20">
                <p className="text-sm font-semibold mb-2">ML Pipeline</p>
                <p className="text-xs opacity-80">Stage 1: VADER + MLP → Positive / Neutral / Negative</p>
                <p className="text-xs opacity-80">Stage 2: Multi-input DNN → Low / Medium / High engagement</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 bg-gradient-to-r from-[#6C2BD9] to-[#14B8A6] text-white text-center">
        <div className="max-w-3xl mx-auto px-6">
          <h2 className="text-3xl md:text-4xl font-bold mb-4">Ready to Make Smarter Marketing Decisions?</h2>
          <p className="text-lg opacity-90 mb-8">Join INFLUENZA and replace follower-count guesswork with data-driven creator selection.</p>
          <Link to="/register" className="inline-block px-8 py-4 bg-white text-[#6C2BD9] rounded-xl text-lg font-semibold hover:bg-slate-100 transition-colors shadow-lg">
            Create Your Account
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-[#0F172A] text-slate-400 py-12">
        <div className="max-w-7xl mx-auto px-6 text-center">
          <div className="flex items-center justify-center gap-2 mb-4">
            <div className="w-8 h-8 bg-gradient-to-br from-purple-500 to-teal-400 rounded-lg flex items-center justify-center">
              <Zap className="w-5 h-5 text-white" />
            </div>
            <span className="text-xl font-bold text-white">INFLUENZA</span>
          </div>
          <p className="text-sm">CS4214 · Deep Learning and Neural Networks · Innovation Ideathon</p>
          <p className="text-xs mt-2 opacity-60">Predictive Engagement & Sentiment Analyzer for Influencer Marketing</p>
        </div>
      </footer>
    </div>
  );
};

export default Landing;
