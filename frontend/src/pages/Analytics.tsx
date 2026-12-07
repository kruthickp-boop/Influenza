import React, { useState, useEffect } from 'react';
import api from '../api';
import { useAuth } from '../contexts/AuthContext';
import LoadingSpinner from '../components/LoadingSpinner';
import SentimentBadge from '../components/SentimentBadge';
import StatCard from '../components/StatCard';
import {
  BarChart3,
  Users,
  TrendingUp,
  Target,
  MessageSquare,
  ShieldCheck,
  ShieldAlert,
  Sparkles,
  Cpu,
  AlertTriangle,
  CheckCircle2,
  Layers,
  Award
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend
} from 'recharts';

const SAMPLE_COMMENT_PRESETS: { [key: string]: string[] } = {
  positive_creator: [
    "This tech review is amazing! Very helpful 🔥",
    "Best tech channel ever, keep it up!",
    "Love how you explained the features, subscribed!",
    "Great content, learned so much about this gadget",
    "Can you compare this with the previous model?",
    "Your production quality is incredible, well done!"
  ],
  mixed_campaign: [
    "Amazing product review, definitely ordering one today! 🔥",
    "How does the battery life hold up under heavy usage?",
    "Interesting gadget, but feels a bit overpriced for what it offers",
    "Terrible customer service from this brand, broke after two days",
    "Love the camera test, very thorough comparison!",
    "This review is biased, you clearly got paid to say good things"
  ],
  brand_safety_risk: [
    "This review is completely biased and misleading",
    "Terrible product, wasted my money after this review",
    "Stop promoting garbage products to your followers",
    "Clickbait title, the actual content is disappointing",
    "Unsubscribing, the quality has really gone downhill",
    "Scam company, will never buy from this sponsor again"
  ]
};

const Analytics: React.FC = () => {
  const { user } = useAuth();
  const [overview, setOverview] = useState<any>(null);
  const [, setCompanyData] = useState<any>(null);
  const [influencerData, setInfluencerData] = useState<any>(null);
  const [recommendations, setRecommendations] = useState<any[]>([]);
  const [mlInfo, setMlInfo] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  // Single Sentiment Analysis State
  const [sentimentText, setSentimentText] = useState('');
  const [sentimentResult, setSentimentResult] = useState<any>(null);
  const [predicting, setPredicting] = useState(false);

  // Audience Comment Analysis State
  const [commentsInput, setCommentsInput] = useState(SAMPLE_COMMENT_PRESETS.mixed_campaign.join('\n'));
  const [commentAnalysisResult, setCommentAnalysisResult] = useState<any>(null);
  const [analyzingComments, setAnalyzingComments] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [overviewRes, mlRes] = await Promise.all([
          api.get('/api/analytics/overview'),
          api.get('/api/ml/model-info'),
        ]);
        setOverview(overviewRes.data);
        setMlInfo(mlRes.data);

        if (user?.role === 'company') {
          const [compRes, recRes] = await Promise.all([
            api.get('/api/analytics/company'),
            api.post('/api/ml/recommend-influencers', { limit: 10 }),
          ]);
          setCompanyData(compRes.data);
          setRecommendations(recRes.data.recommendations || []);
        }
        if (user?.role === 'influencer' && (user.profile as any)?.id) {
          const infRes = await api.get(`/api/analytics/influencer/${(user.profile as any).id}`);
          setInfluencerData(infRes.data);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [user]);

  const handleSentimentPredict = async () => {
    if (!sentimentText.trim()) return;
    setPredicting(true);
    try {
      const res = await api.post('/api/ml/predict-sentiment', { text: sentimentText });
      setSentimentResult(res.data);
    } catch {
      setSentimentResult({ error: 'Prediction failed' });
    } finally {
      setPredicting(false);
    }
  };

  const handleAnalyzeComments = async () => {
    const commentsList = commentsInput
      .split('\n')
      .map(c => c.trim())
      .filter(c => c.length > 0);

    if (commentsList.length === 0) return;
    setAnalyzingComments(true);
    try {
      const res = await api.post('/api/ml/analyze-comments', { comments: commentsList });
      setCommentAnalysisResult(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setAnalyzingComments(false);
    }
  };

  if (loading) return <LoadingSpinner />;

  const sentimentDist = overview?.sentiment_distribution || {};
  const sentimentChartData = Object.entries(sentimentDist).map(([k, v]) => ({ name: k, value: v as number }));

  const engagementDist = overview?.engagement_distribution || {};
  const engagementChartData = Object.entries(engagementDist)
    .filter(([, v]) => (v as number) > 0)
    .map(([k, v]) => ({ name: k.charAt(0).toUpperCase() + k.slice(1), value: v as number }));

  const nicheDist = overview?.niche_distribution || {};
  const nicheChartData = Object.entries(nicheDist)
    .sort((a, b) => (b[1] as number) - (a[1] as number))
    .slice(0, 8)
    .map(([k, v]) => ({ name: k, value: v as number }));

  const deepLearning = mlInfo?.deep_learning;

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between mb-6 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Analytics & Deep Learning Intelligence</h1>
          <p className="text-slate-500 text-sm mt-1">
            Platform performance metrics, BiLSTM & BERT sentiment models, and audience comment brand safety analysis.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="px-3 py-1 rounded-full text-xs font-semibold bg-purple-100 text-[#6C2BD9] flex items-center gap-1.5">
            <Cpu className="w-3.5 h-3.5" /> BiLSTM + BERT Active
          </span>
          <span className="px-3 py-1 rounded-full text-xs font-semibold bg-teal-100 text-teal-700 flex items-center gap-1.5">
            <ShieldCheck className="w-3.5 h-3.5" /> Brand Safety Ready
          </span>
        </div>
      </div>

      {/* Overview Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <StatCard icon={Users} label="Total Influencers" value={(overview?.total_influencers || 0).toLocaleString()} />
        <StatCard icon={Target} label="Companies" value={overview?.total_companies || 0} iconColor="text-teal-500" iconBgColor="bg-teal-100" />
        <StatCard icon={BarChart3} label="Campaigns" value={overview?.total_campaigns || 0} iconColor="text-blue-500" iconBgColor="bg-blue-100" />
        <StatCard icon={TrendingUp} label="Sponsorships" value={overview?.total_sponsorships || 0} iconColor="text-green-500" iconBgColor="bg-green-100" />
      </div>

      {/* Deep Learning Model Benchmark Showcase */}
      {deepLearning && (
        <div className="bg-gradient-to-r from-purple-900 to-indigo-900 text-white rounded-xl p-6 mb-8 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="p-2.5 bg-white/10 rounded-lg">
                <Sparkles className="w-6 h-6 text-teal-300" />
              </div>
              <div>
                <h3 className="text-lg font-bold">Deep Learning Sequence & Transformer Benchmark</h3>
                <p className="text-purple-200 text-xs">
                  CS4214 Stage 1 Model Comparison trained on audience comment dataset ({deepLearning.dataset?.total_samples} samples)
                </p>
              </div>
            </div>
            <span className="text-xs bg-white/20 px-3 py-1 rounded-full font-medium">PyTorch CPU</span>
          </div>

          <div className="grid md:grid-cols-3 gap-4 mt-4">
            {/* VADER Baseline */}
            <div className="bg-white/10 backdrop-blur rounded-lg p-4 border border-white/10">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-purple-200 uppercase font-semibold">Baseline</span>
                <span className="text-xs bg-amber-400/20 text-amber-300 px-2 py-0.5 rounded">Rule-Based</span>
              </div>
              <h4 className="font-bold text-base mb-1">VADER Lexicon</h4>
              <div className="flex justify-between items-end mt-4">
                <div>
                  <p className="text-xs text-purple-200">Accuracy</p>
                  <p className="text-2xl font-black text-amber-300">
                    {((deepLearning.models?.vader_baseline?.accuracy || 0.6795) * 100).toFixed(1)}%
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-xs text-purple-200">Macro-F1</p>
                  <p className="text-lg font-bold text-white">
                    {((deepLearning.models?.vader_baseline?.macro_f1 || 0.6771) * 100).toFixed(1)}%
                  </p>
                </div>
              </div>
            </div>

            {/* Bidirectional LSTM */}
            <div className="bg-white/10 backdrop-blur rounded-lg p-4 border border-teal-400/40 relative">
              <span className="absolute -top-2.5 right-3 bg-teal-400 text-teal-950 text-[10px] font-bold px-2 py-0.5 rounded-full uppercase">
                Sequential
              </span>
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-teal-200 uppercase font-semibold">Sequence Model</span>
                <span className="text-xs bg-teal-400/20 text-teal-300 px-2 py-0.5 rounded">2-Layer BiLSTM</span>
              </div>
              <h4 className="font-bold text-base mb-1">Bidirectional LSTM</h4>
              <div className="flex justify-between items-end mt-4">
                <div>
                  <p className="text-xs text-purple-200">Accuracy</p>
                  <p className="text-2xl font-black text-teal-300">
                    {((deepLearning.models?.bilstm?.accuracy || 0.973) * 100).toFixed(1)}%
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-xs text-purple-200">Macro-F1</p>
                  <p className="text-lg font-bold text-white">
                    {((deepLearning.models?.bilstm?.macro_f1 || 0.9735) * 100).toFixed(1)}%
                  </p>
                </div>
              </div>
            </div>

            {/* BERT Transformer */}
            <div className="bg-white/10 backdrop-blur rounded-lg p-4 border border-purple-400/40 relative">
              <span className="absolute -top-2.5 right-3 bg-purple-400 text-purple-950 text-[10px] font-bold px-2 py-0.5 rounded-full uppercase">
                Self-Attention
              </span>
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-purple-200 uppercase font-semibold">Transformer</span>
                <span className="text-xs bg-purple-400/20 text-purple-300 px-2 py-0.5 rounded">BERT Encoder</span>
              </div>
              <h4 className="font-bold text-base mb-1">Fine-Tuned BERT</h4>
              <div className="flex justify-between items-end mt-4">
                <div>
                  <p className="text-xs text-purple-200">Accuracy</p>
                  <p className="text-2xl font-black text-purple-300">
                    {((deepLearning.models?.bert_transformer?.accuracy || 0.9691) * 100).toFixed(1)}%
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-xs text-purple-200">Macro-F1</p>
                  <p className="text-lg font-bold text-white">
                    {((deepLearning.models?.bert_transformer?.macro_f1 || 0.9689) * 100).toFixed(1)}%
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Audience Comment Text Analysis & Brand Safety Section */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 mb-8 shadow-sm">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4">
          <div className="flex items-center gap-2">
            <div className="p-2 bg-teal-50 rounded-lg text-teal-600">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-lg font-bold text-slate-900">Audience Comment Text Analysis & Brand Safety</h3>
              <p className="text-xs text-slate-500">
                Analyze batch comments using BiLSTM + BERT Transformer consensus to calculate Brand Safety Scores and detect toxic remarks.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-xs text-slate-400">Load sample:</span>
            <button
              onClick={() => setCommentsInput(SAMPLE_COMMENT_PRESETS.positive_creator.join('\n'))}
              className="text-xs px-2.5 py-1 rounded bg-slate-100 hover:bg-slate-200 text-slate-700 transition"
            >
              Positive
            </button>
            <button
              onClick={() => setCommentsInput(SAMPLE_COMMENT_PRESETS.mixed_campaign.join('\n'))}
              className="text-xs px-2.5 py-1 rounded bg-slate-100 hover:bg-slate-200 text-slate-700 transition"
            >
              Mixed
            </button>
            <button
              onClick={() => setCommentsInput(SAMPLE_COMMENT_PRESETS.brand_safety_risk.join('\n'))}
              className="text-xs px-2.5 py-1 rounded bg-red-50 hover:bg-red-100 text-red-700 transition"
            >
              Risk / Toxic
            </button>
          </div>
        </div>

        <div className="mb-4">
          <label className="block text-xs font-semibold text-slate-600 mb-1">
            Audience Comments (One comment per line):
          </label>
          <textarea
            rows={5}
            value={commentsInput}
            onChange={e => setCommentsInput(e.target.value)}
            className="w-full px-3.5 py-2.5 rounded-lg border border-slate-200 focus:ring-2 focus:ring-[#6C2BD9] focus:border-transparent outline-none text-sm font-mono"
            placeholder="Paste raw comments here, one per line..."
          />
        </div>

        <div className="flex justify-end mb-6">
          <button
            onClick={handleAnalyzeComments}
            disabled={analyzingComments}
            className="px-6 py-2.5 bg-[#6C2BD9] text-white rounded-lg font-medium hover:bg-purple-700 disabled:opacity-50 flex items-center gap-2 shadow-sm transition"
          >
            {analyzingComments ? (
              <>
                <LoadingSpinner /> Analyzing with BiLSTM & BERT...
              </>
            ) : (
              <>
                <Cpu className="w-4 h-4" /> Run Deep Learning Comment Analysis
              </>
            )}
          </button>
        </div>

        {/* Comment Analysis Results */}
        {commentAnalysisResult && (
          <div className="space-y-6 pt-4 border-t border-slate-100">
            {/* Top Metric Cards */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Brand Safety Score</p>
                <div className="flex items-baseline gap-2">
                  <span
                    className={`text-3xl font-black ${
                      commentAnalysisResult.brand_safety_score >= 70
                        ? 'text-green-600'
                        : commentAnalysisResult.brand_safety_score >= 45
                        ? 'text-amber-600'
                        : 'text-red-600'
                    }`}
                  >
                    {commentAnalysisResult.brand_safety_score}%
                  </span>
                </div>
                <p className="text-xs font-medium text-slate-600 mt-1 flex items-center gap-1">
                  {commentAnalysisResult.brand_safety_score >= 70 ? (
                    <CheckCircle2 className="w-3.5 h-3.5 text-green-500 inline" />
                  ) : (
                    <AlertTriangle className="w-3.5 h-3.5 text-red-500 inline" />
                  )}
                  {commentAnalysisResult.risk_level}
                </p>
              </div>

              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Comments Analyzed</p>
                <span className="text-3xl font-black text-slate-900">{commentAnalysisResult.total_comments}</span>
                <p className="text-xs text-slate-500 mt-1">Processed in batch</p>
              </div>

              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Model Agreement</p>
                <span className="text-3xl font-black text-teal-600">{commentAnalysisResult.model_agreement_rate}%</span>
                <p className="text-xs text-slate-500 mt-1">BiLSTM & BERT Consensus</p>
              </div>

              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Flagged Risk Comments</p>
                <span
                  className={`text-3xl font-black ${
                    commentAnalysisResult.toxic_comments?.length > 0 ? 'text-red-600' : 'text-slate-900'
                  }`}
                >
                  {commentAnalysisResult.toxic_comments?.length || 0}
                </span>
                <p className="text-xs text-slate-500 mt-1">Negative or toxic sentiment</p>
              </div>
            </div>

            {/* Sentiment Breakdown Progress Bars */}
            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
              <p className="text-xs font-bold text-slate-700 uppercase mb-3">Audience Sentiment Breakdown</p>
              <div className="grid grid-cols-3 gap-4 text-center">
                <div>
                  <span className="text-xs font-semibold text-green-700">
                    Positive: {commentAnalysisResult.percentages?.positive}% ({commentAnalysisResult.breakdown?.Positive})
                  </span>
                  <div className="w-full bg-slate-200 rounded-full h-2.5 mt-1.5 overflow-hidden">
                    <div
                      className="bg-green-500 h-2.5 rounded-full"
                      style={{ width: `${commentAnalysisResult.percentages?.positive}%` }}
                    />
                  </div>
                </div>
                <div>
                  <span className="text-xs font-semibold text-amber-700">
                    Neutral: {commentAnalysisResult.percentages?.neutral}% ({commentAnalysisResult.breakdown?.Neutral})
                  </span>
                  <div className="w-full bg-slate-200 rounded-full h-2.5 mt-1.5 overflow-hidden">
                    <div
                      className="bg-amber-500 h-2.5 rounded-full"
                      style={{ width: `${commentAnalysisResult.percentages?.neutral}%` }}
                    />
                  </div>
                </div>
                <div>
                  <span className="text-xs font-semibold text-red-700">
                    Negative: {commentAnalysisResult.percentages?.negative}% ({commentAnalysisResult.breakdown?.Negative})
                  </span>
                  <div className="w-full bg-slate-200 rounded-full h-2.5 mt-1.5 overflow-hidden">
                    <div
                      className="bg-red-500 h-2.5 rounded-full"
                      style={{ width: `${commentAnalysisResult.percentages?.negative}%` }}
                    />
                  </div>
                </div>
              </div>
            </div>

            {/* Flagged Toxic Comments Warning */}
            {commentAnalysisResult.toxic_comments?.length > 0 && (
              <div className="p-4 rounded-xl bg-red-50 border border-red-200">
                <div className="flex items-center gap-2 mb-2 text-red-800 font-semibold text-sm">
                  <ShieldAlert className="w-4 h-4 text-red-600" />
                  <span>Flagged Brand Safety Comments ({commentAnalysisResult.toxic_comments.length})</span>
                </div>
                <div className="space-y-1.5">
                  {commentAnalysisResult.toxic_comments.map((t: any, idx: number) => (
                    <div key={idx} className="text-xs bg-white p-2.5 rounded border border-red-100 text-slate-800 flex justify-between items-center">
                      <span className="font-medium">"{t.comment}"</span>
                      <span className="text-red-600 font-bold bg-red-50 px-2 py-0.5 rounded text-[11px]">
                        {t.sentiment} ({((t.confidence || 0) * 100).toFixed(0)}%)
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Detailed Comment-Level Comparison Table */}
            <div>
              <p className="text-xs font-bold text-slate-700 uppercase mb-2">Comment-Level Model Predictions</p>
              <div className="overflow-x-auto border border-slate-200 rounded-lg">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-100 text-slate-700 font-semibold border-b border-slate-200">
                    <tr>
                      <th className="p-3">Comment Text</th>
                      <th className="p-3 text-center">Primary</th>
                      <th className="p-3 text-center">BiLSTM</th>
                      <th className="p-3 text-center">BERT Transformer</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {commentAnalysisResult.comments_sample?.map((item: any, idx: number) => (
                      <tr key={idx} className="hover:bg-slate-50">
                        <td className="p-3 text-slate-800 font-medium max-w-md truncate">{item.comment}</td>
                        <td className="p-3 text-center">
                          <SentimentBadge sentiment={item.sentiment} />
                        </td>
                        <td className="p-3 text-center">
                          <span
                            className={`px-2 py-0.5 rounded text-[11px] font-semibold ${
                              item.bilstm_sentiment === 'Positive'
                                ? 'bg-green-100 text-green-700'
                                : item.bilstm_sentiment === 'Negative'
                                ? 'bg-red-100 text-red-700'
                                : 'bg-amber-100 text-amber-700'
                            }`}
                          >
                            {item.bilstm_sentiment}
                          </span>
                        </td>
                        <td className="p-3 text-center">
                          <span
                            className={`px-2 py-0.5 rounded text-[11px] font-semibold ${
                              item.bert_sentiment === 'Positive'
                                ? 'bg-green-100 text-green-700'
                                : item.bert_sentiment === 'Negative'
                                ? 'bg-red-100 text-red-700'
                                : 'bg-amber-100 text-amber-700'
                            }`}
                          >
                            {item.bert_sentiment}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="grid md:grid-cols-2 gap-8 mb-8">
        {/* Sentiment Distribution */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">Dataset Sentiment Distribution</h3>
          {sentimentChartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie data={sentimentChartData} cx="50%" cy="50%" innerRadius={60} outerRadius={100} paddingAngle={5} dataKey="value">
                  {sentimentChartData.map((_, i) => (
                    <Cell key={i} fill={['#10B981', '#F59E0B', '#EF4444'][i % 3]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[250px] flex items-center justify-center text-slate-400">No data</div>
          )}
        </div>

        {/* Engagement Distribution */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">Engagement Level Distribution</h3>
          {engagementChartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={engagementChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="value" fill="#6C2BD9" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[250px] flex items-center justify-center text-slate-400">No data</div>
          )}
        </div>
      </div>

      {/* Niche Distribution */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 mb-8">
        <h3 className="text-lg font-semibold text-slate-900 mb-4">Content Niche Distribution</h3>
        {nicheChartData.length > 0 ? (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={nicheChartData} layout="vertical" margin={{ left: 80 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis type="number" tick={{ fontSize: 12 }} />
              <YAxis dataKey="name" type="category" tick={{ fontSize: 12 }} width={80} />
              <Tooltip />
              <Bar dataKey="value" fill="#14B8A6" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-[300px] flex items-center justify-center text-slate-400">No data</div>
        )}
      </div>

      {/* Single Sentiment Prediction Tool */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 mb-8">
        <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
          <MessageSquare className="w-5 h-5 text-[#6C2BD9]" /> Single Text Sentiment Predictor
        </h3>
        <p className="text-sm text-slate-500 mb-3">
          Enter a single caption or audience remark to compare predictions across VADER, BiLSTM, and BERT Transformer.
        </p>
        <div className="flex gap-3 mb-4">
          <input
            type="text"
            value={sentimentText}
            onChange={e => setSentimentText(e.target.value)}
            className="flex-1 px-4 py-3 rounded-lg border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none"
            placeholder="e.g. This tech review is amazing! Very helpful 🔥"
            onKeyDown={e => e.key === 'Enter' && handleSentimentPredict()}
          />
          <button
            onClick={handleSentimentPredict}
            disabled={predicting}
            className="px-6 py-3 bg-[#6C2BD9] text-white rounded-lg font-medium hover:bg-purple-700 disabled:opacity-50 shrink-0 transition"
          >
            {predicting ? 'Analyzing...' : 'Analyze'}
          </button>
        </div>
        {sentimentResult && !sentimentResult.error && (
          <div className="p-4 bg-slate-50 rounded-lg space-y-4">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <p className="text-xs text-slate-500 mb-1">Final Decision</p>
                <SentimentBadge sentiment={sentimentResult.sentiment} />
              </div>
              <div>
                <p className="text-xs text-slate-500 mb-1">Confidence</p>
                <p className="text-lg font-bold text-slate-900">{((sentimentResult.confidence || 0) * 100).toFixed(1)}%</p>
              </div>
              <div>
                <p className="text-xs text-slate-500 mb-1">Primary Engine</p>
                <p className="text-sm font-semibold text-slate-700">{sentimentResult.method}</p>
              </div>
              <div>
                <p className="text-xs text-slate-500 mb-1">VADER Compound</p>
                <p className="text-lg font-bold text-slate-900">{sentimentResult.score?.toFixed(4)}</p>
              </div>
            </div>

            {/* Model Comparison Breakdown */}
            <div className="pt-3 border-t border-slate-200 grid md:grid-cols-3 gap-3 text-xs">
              <div className="bg-white p-3 rounded border border-slate-200">
                <span className="font-semibold text-slate-600 block mb-1">VADER Lexicon</span>
                <span className="text-slate-800">
                  Pos: {sentimentResult.vader_scores?.positive} | Neu: {sentimentResult.vader_scores?.neutral} | Neg: {sentimentResult.vader_scores?.negative}
                </span>
              </div>
              <div className="bg-white p-3 rounded border border-teal-200">
                <span className="font-semibold text-teal-700 block mb-1">BiLSTM Sequence</span>
                <span className="text-slate-800 font-bold">
                  {sentimentResult.bilstm?.sentiment || 'Neutral'} ({((sentimentResult.bilstm?.confidence || 0) * 100).toFixed(1)}%)
                </span>
              </div>
              <div className="bg-white p-3 rounded border border-purple-200">
                <span className="font-semibold text-[#6C2BD9] block mb-1">BERT Transformer</span>
                <span className="text-slate-800 font-bold">
                  {sentimentResult.bert_transformer?.sentiment || 'Neutral'} ({((sentimentResult.bert_transformer?.confidence || 0) * 100).toFixed(1)}%)
                </span>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Company: Recommended Influencers */}
      {user?.role === 'company' && recommendations.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 mb-8">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">AI-Recommended Influencers</h3>
          <div className="space-y-3">
            {recommendations.slice(0, 5).map((r, i) => (
              <div key={i} className="flex items-center justify-between p-4 rounded-lg border border-slate-100 hover:bg-slate-50">
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-full bg-gradient-to-br from-purple-500 to-teal-400 flex items-center justify-center text-white font-bold text-sm">
                    {(r.name || 'U')[0].toUpperCase()}
                  </div>
                  <div>
                    <p className="font-medium text-slate-900">{r.name}</p>
                    <div className="flex gap-2 mt-1">
                      {r.match_reasons?.slice(0, 2).map((reason: string, j: number) => (
                        <span key={j} className="text-xs bg-purple-100 text-purple-700 px-2 py-0.5 rounded-full">
                          {reason}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-lg font-bold text-[#6C2BD9]">{r.match_score}%</p>
                  <p className="text-xs text-slate-400">match score</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Influencer: Peer Comparison */}
      {user?.role === 'influencer' && influencerData && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 mb-8">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">Your Performance vs Peers</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {[
              {
                label: 'Your Engagement',
                value: `${influencerData.engagement_metrics?.engagement_rate?.toFixed(2)}%`,
                sub: `Peer avg: ${influencerData.peer_comparison?.peer_avg_engagement?.toFixed(2)}%`
              },
              {
                label: 'Your Followers',
                value: (influencerData.engagement_metrics?.avg_likes || 0).toLocaleString(),
                sub: `Peer avg: ${Math.round(influencerData.peer_comparison?.peer_avg_likes || 0).toLocaleString()}`
              },
              {
                label: 'Sponsorships',
                value: influencerData.sponsorship_stats?.total_requests || 0,
                sub: `${influencerData.sponsorship_stats?.accepted || 0} accepted`
              },
              {
                label: 'Acceptance Rate',
                value: `${((influencerData.sponsorship_stats?.acceptance_rate || 0) * 100).toFixed(0)}%`,
                sub: 'of requests accepted'
              },
            ].map((item, i) => (
              <div key={i} className="p-4 bg-slate-50 rounded-lg">
                <p className="text-xs text-slate-500 mb-1">{item.label}</p>
                <p className="text-xl font-bold text-slate-900">{item.value}</p>
                <p className="text-xs text-slate-400 mt-1">{item.sub}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Stage 2 Advanced: OOF Stacking & QWK & Gold Test */}
      {mlInfo?.stage2_advanced && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 mb-8 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <div className="p-2 bg-indigo-50 rounded-lg text-indigo-600">
              <Layers className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-lg font-bold text-slate-900">Stage 2: Out-of-Fold (OOF) 5-Fold Stacking & QWK Metric</h3>
              <p className="text-xs text-slate-500">
                Multi-model stacked ensemble (MLP + GBDT + Random Forest) evaluated using Quadratic Weighted Kappa (QWK) and 30-sample Gold Test.
              </p>
            </div>
          </div>

          <div className="grid md:grid-cols-3 gap-4 mb-6">
            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
              <span className="text-xs font-semibold text-slate-500 uppercase">5-Fold OOF Ensemble</span>
              <p className="text-xl font-bold text-slate-900 mt-1">Stacked Meta-Learner</p>
              <p className="text-xs text-slate-500 mt-1">3 Base Learners: MLP, GBDT, Random Forest</p>
            </div>

            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
              <span className="text-xs font-semibold text-slate-500 uppercase">Metric: Quadratic Weighted Kappa</span>
              <p className="text-xl font-bold text-indigo-600 mt-1">QWK Penalisation</p>
              <p className="text-xs text-slate-500 mt-1">Penalises distant ordinal misclassifications heavily</p>
            </div>

            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
              <span className="text-xs font-semibold text-slate-500 uppercase">Gold Test Subset</span>
              <p className="text-xl font-bold text-teal-600 mt-1">
                {mlInfo.stage2_advanced.gold_test_subset?.total_samples || 30} Scenarios
              </p>
              <p className="text-xs text-slate-500 mt-1">Hand-labelled edge cases: Low / Med / High</p>
            </div>
          </div>

          {/* OOF Performance Table */}
          <div className="overflow-x-auto border border-slate-200 rounded-lg">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-100 text-slate-700 font-semibold border-b border-slate-200">
                <tr>
                  <th className="p-3">Model Architecture</th>
                  <th className="p-3 text-center">OOF Macro-F1</th>
                  <th className="p-3 text-center">OOF QWK</th>
                  <th className="p-3 text-center">Gold Test Accuracy</th>
                  <th className="p-3 text-center">Gold Test QWK</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {Object.entries(mlInfo.stage2_advanced.oof_5fold_stacking?.per_model_oof_metrics || {}).map(
                  ([name, metrics]: [string, any]) => {
                    const goldM = mlInfo.stage2_advanced.gold_test_subset?.evaluation_results?.[name] || {};
                    const isStacked = name === 'stacked_ensemble';
                    return (
                      <tr key={name} className={isStacked ? 'bg-purple-50/50 font-bold' : 'hover:bg-slate-50'}>
                        <td className="p-3 flex items-center gap-1.5">
                          {isStacked && <Award className="w-3.5 h-3.5 text-[#6C2BD9]" />}
                          <span className="capitalize">{name.replace(/_/g, ' ')}</span>
                          {isStacked && (
                            <span className="text-[10px] bg-[#6C2BD9] text-white px-1.5 py-0.2 rounded font-normal ml-1">
                              Ensemble
                            </span>
                          )}
                        </td>
                        <td className="p-3 text-center text-slate-700">
                          {metrics.mean_f1?.toFixed(4)} {metrics.std_f1 ? `± ${metrics.std_f1?.toFixed(4)}` : ''}
                        </td>
                        <td className="p-3 text-center text-slate-700">{metrics.mean_qwk?.toFixed(4)}</td>
                        <td className="p-3 text-center text-slate-700">
                          {goldM.accuracy !== undefined ? `${(goldM.accuracy * 100).toFixed(1)}%` : '—'}
                        </td>
                        <td className="p-3 text-center text-slate-700">
                          {goldM.qwk !== undefined ? goldM.qwk?.toFixed(4) : '—'}
                        </td>
                      </tr>
                    );
                  }
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* ML Model Info */}
      {mlInfo && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">ML & Deep Learning Model Status</h3>
          <div className="grid md:grid-cols-3 gap-4">
            {Object.entries(mlInfo.models_available || {}).map(([name, available]) => (
              <div key={name} className="flex items-center gap-3 p-3 rounded-lg bg-slate-50 border border-slate-100">
                <div className={`w-3 h-3 rounded-full ${available ? 'bg-green-500' : 'bg-red-500'}`}></div>
                <span className="text-xs font-medium text-slate-700">
                  {name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                </span>
                <span className={`text-[11px] ml-auto font-bold ${available ? 'text-green-600' : 'text-red-600'}`}>
                  {available ? 'Active' : 'Offline'}
                </span>
              </div>
            ))}
          </div>
          {mlInfo.pipeline?.training_date && (
            <p className="text-xs text-slate-400 mt-4">Pipeline version synchronized with PyTorch CPU backend.</p>
          )}
        </div>
      )}
    </div>
  );
};

export default Analytics;
