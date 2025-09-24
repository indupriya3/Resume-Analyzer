import React, { useState, useRef } from 'react';
import './App.css';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || "http://localhost:8001";
const API = `${BACKEND_URL}/api`;


function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
      const allowedTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/msword', 'text/plain'];
      if (allowedTypes.includes(file.type)) {
        setSelectedFile(file);
        setError(null);
      } else {
        setError('Please select a PDF, DOC, DOCX, or TXT file');
        setSelectedFile(null);
      }
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      const file = files[0];
      const allowedTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/msword', 'text/plain'];
      if (allowedTypes.includes(file.type)) {
        setSelectedFile(file);
        setError(null);
      } else {
        setError('Please select a PDF, DOC, DOCX, or TXT file');
      }
    }
  };

  const analyzeResume = async () => {
    if (!selectedFile) {
      setError('Please select a file first');
      return;
    }

    setLoading(true);
    setError(null);
    setAnalysisResult(null);

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await axios.post(`${API}/analyze-resume`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setAnalysisResult(response.data);
    } catch (err) {
      console.error('Error analyzing resume:', err);
      setError(err.response?.data?.detail || 'Failed to analyze resume. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setSelectedFile(null);
    setAnalysisResult(null);
    setError(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreBackground = (score) => {
    if (score >= 80) return 'bg-green-100';
    if (score >= 60) return 'bg-yellow-100';
    return 'bg-red-100';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Smart Resume Analyzer
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Upload your resume and discover the best job matches, identify skill gaps, 
            and get personalized upskilling recommendations powered by AI.
          </p>
        </div>

        {/* Upload Section */}
        <div className="max-w-2xl mx-auto mb-8">
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h2 className="text-2xl font-semibold mb-4 text-gray-800">Upload Your Resume</h2>
            
            {/* File Upload Area */}
            <div
              className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-blue-400 transition-colors"
              onDragOver={handleDragOver}
              onDrop={handleDrop}
            >
              <div className="mb-4">
                <svg className="w-12 h-12 text-gray-400 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                </svg>
                <p className="text-gray-600 mb-2">
                  Drag and drop your resume here, or
                </p>
                <input
                  ref={fileInputRef}
                  type="file"
                  onChange={handleFileSelect}
                  accept=".pdf,.doc,.docx,.txt"
                  className="hidden"
                  id="file-upload"
                />
                <label
                  htmlFor="file-upload"
                  className="inline-block bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 cursor-pointer transition-colors"
                >
                  Choose File
                </label>
              </div>
              
              {selectedFile && (
                <div className="mt-4 p-3 bg-green-50 rounded-lg">
                  <p className="text-green-700 font-medium">
                    ✓ {selectedFile.name} selected
                  </p>
                  <p className="text-sm text-green-600">
                    Size: {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                  </p>
                </div>
              )}
              
              <p className="text-sm text-gray-500 mt-2">
                Supported formats: PDF, DOC, DOCX, TXT (Max 10MB)
              </p>
            </div>

            {error && (
              <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
                <p className="text-red-700">{error}</p>
              </div>
            )}

            {/* Analyze Button */}
            <div className="mt-6 flex gap-4">
              <button
                onClick={analyzeResume}
                disabled={!selectedFile || loading}
                className="flex-1 bg-gradient-to-r from-blue-600 to-purple-600 text-white px-8 py-3 rounded-lg font-semibold disabled:opacity-50 hover:from-blue-700 hover:to-purple-700 transition-all duration-200 transform hover:scale-105"
              >
                {loading ? (
                  <div className="flex items-center justify-center">
                    <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Analyzing...
                  </div>
                ) : (
                  'Analyze Resume'
                )}
              </button>
              
              <button
                onClick={resetForm}
                className="px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
              >
                Reset
              </button>
            </div>
          </div>
        </div>

        {/* Results Section */}
        {analysisResult && (
          <div className="max-w-6xl mx-auto space-y-8">
            {/* Summary Card */}
            <div className="bg-white rounded-lg shadow-lg p-6">
              <h2 className="text-2xl font-bold mb-4 text-gray-800">Analysis Summary</h2>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="text-center">
                  <div className="text-3xl font-bold text-blue-600 mb-2">
                    {analysisResult.summary.total_skills_found}
                  </div>
                  <p className="text-gray-600">Skills Identified</p>
                </div>
                <div className="text-center">
                  <div className={`text-3xl font-bold mb-2 ${getScoreColor(analysisResult.summary.best_match_score)}`}>
                    {analysisResult.summary.best_match_score}%
                  </div>
                  <p className="text-gray-600">Best Job Match</p>
                </div>
                <div className="text-center">
                  <div className="text-3xl font-bold text-purple-600 mb-2">
                    {analysisResult.job_matches.length}
                  </div>
                  <p className="text-gray-600">Job Matches Found</p>
                </div>
              </div>
              
              <div className="mt-6 p-4 bg-blue-50 rounded-lg">
                <h3 className="font-semibold text-blue-800 mb-2">Recommendation:</h3>
                <p className="text-blue-700">{analysisResult.summary.recommended_action}</p>
              </div>
            </div>

            {/* Personal Information */}
            {(analysisResult.parsed_data.email || analysisResult.parsed_data.phone || analysisResult.parsed_data.experience_years > 0) && (
              <div className="bg-white rounded-lg shadow-lg p-6">
                <h2 className="text-2xl font-bold mb-4 text-gray-800">Extracted Information</h2>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {analysisResult.parsed_data.email && (
                    <div>
                      <p className="text-sm text-gray-600">Email</p>
                      <p className="font-medium">{analysisResult.parsed_data.email}</p>
                    </div>
                  )}
                  {analysisResult.parsed_data.phone && (
                    <div>
                      <p className="text-sm text-gray-600">Phone</p>
                      <p className="font-medium">{analysisResult.parsed_data.phone}</p>
                    </div>
                  )}
                  {analysisResult.parsed_data.experience_years > 0 && (
                    <div>
                      <p className="text-sm text-gray-600">Experience</p>
                      <p className="font-medium">{analysisResult.parsed_data.experience_years} years</p>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Skills Section */}
            {analysisResult.parsed_data.skills.length > 0 && (
              <div className="bg-white rounded-lg shadow-lg p-6">
                <h2 className="text-2xl font-bold mb-4 text-gray-800">Identified Skills</h2>
                <div className="flex flex-wrap gap-2">
                  {analysisResult.parsed_data.skills.map((skill, index) => (
                    <span
                      key={index}
                      className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-medium"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Job Matches */}
            <div className="bg-white rounded-lg shadow-lg p-6">
              <h2 className="text-2xl font-bold mb-6 text-gray-800">Top Job Matches</h2>
              <div className="space-y-6">
                {analysisResult.job_matches.map((match, index) => (
                  <div key={index} className={`border rounded-lg p-6 ${getScoreBackground(match.overall_match_score)}`}>
                    <div className="flex justify-between items-start mb-4">
                      <div>
                        <h3 className="text-xl font-semibold text-gray-800">{match.job_title}</h3>
                        <p className="text-gray-600">{match.company}</p>
                      </div>
                      <div className="text-right">
                        <div className={`text-2xl font-bold ${getScoreColor(match.overall_match_score)}`}>
                          {match.overall_match_score}%
                        </div>
                        <p className="text-sm text-gray-600">Overall Match</p>
                      </div>
                    </div>

                    <p className="text-gray-700 mb-4">{match.description}</p>

                    {/* Match Breakdown */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                      <div className="text-center p-3 bg-white rounded-lg">
                        <div className={`text-lg font-bold ${getScoreColor(match.required_skill_match)}`}>
                          {match.required_skill_match}%
                        </div>
                        <p className="text-sm text-gray-600">Required Skills</p>
                      </div>
                      <div className="text-center p-3 bg-white rounded-lg">
                        <div className={`text-lg font-bold ${getScoreColor(match.preferred_skill_match)}`}>
                          {match.preferred_skill_match}%
                        </div>
                        <p className="text-sm text-gray-600">Preferred Skills</p>
                      </div>
                      <div className="text-center p-3 bg-white rounded-lg">
                        <div className={`text-lg font-bold ${getScoreColor(match.experience_match)}`}>
                          {match.experience_match}%
                        </div>
                        <p className="text-sm text-gray-600">Experience Match</p>
                      </div>
                    </div>

                    {/* Matching Skills */}
                    {match.matching_skills.length > 0 && (
                      <div className="mb-4">
                        <h4 className="font-semibold text-green-800 mb-2">✓ Your Matching Skills:</h4>
                        <div className="flex flex-wrap gap-2">
                          {match.matching_skills.map((skill, skillIndex) => (
                            <span key={skillIndex} className="px-2 py-1 bg-green-100 text-green-800 rounded text-sm">
                              {skill}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Missing Skills */}
                    {match.missing_required_skills.length > 0 && (
                      <div className="mb-4">
                        <h4 className="font-semibold text-red-800 mb-2">⚠ Missing Required Skills:</h4>
                        <div className="flex flex-wrap gap-2">
                          {match.missing_required_skills.map((skill, skillIndex) => (
                            <span key={skillIndex} className="px-2 py-1 bg-red-100 text-red-800 rounded text-sm">
                              {skill}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {match.missing_preferred_skills.length > 0 && (
                      <div>
                        <h4 className="font-semibold text-yellow-800 mb-2">💡 Missing Preferred Skills:</h4>
                        <div className="flex flex-wrap gap-2">
                          {match.missing_preferred_skills.map((skill, skillIndex) => (
                            <span key={skillIndex} className="px-2 py-1 bg-yellow-100 text-yellow-800 rounded text-sm">
                              {skill}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Upskilling Suggestions */}
            {analysisResult.upskilling_suggestions.top_skills_to_learn.length > 0 && (
              <div className="bg-white rounded-lg shadow-lg p-6">
                <h2 className="text-2xl font-bold mb-6 text-gray-800">Upskilling Recommendations</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {analysisResult.upskilling_suggestions.top_skills_to_learn.map((suggestion, index) => (
                    <div key={index} className="border rounded-lg p-4">
                      <div className="flex justify-between items-start mb-3">
                        <h3 className="font-semibold text-lg text-gray-800 capitalize">{suggestion.skill}</h3>
                        <div className="flex items-center">
                          <span className={`px-2 py-1 rounded text-sm font-medium ${
                            suggestion.priority === 'High' ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800'
                          }`}>
                            {suggestion.priority}
                          </span>
                          <span className="ml-2 text-sm text-gray-600">
                            {suggestion.demand_frequency} job{suggestion.demand_frequency > 1 ? 's' : ''}
                          </span>
                        </div>
                      </div>
                      
                      <div>
                        <p className="text-sm font-medium text-gray-700 mb-2">Learning Resources:</p>
                        <ul className="text-sm text-gray-600 space-y-1">
                          {suggestion.learning_resources.map((resource, resourceIndex) => (
                            <li key={resourceIndex} className="flex items-center">
                              <span className="w-1.5 h-1.5 bg-blue-500 rounded-full mr-2"></span>
                              {resource}
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="mt-6 p-4 bg-purple-50 rounded-lg">
                  <h3 className="font-semibold text-purple-800 mb-2">Overall Strategy:</h3>
                  <p className="text-purple-700">{analysisResult.upskilling_suggestions.overall_recommendation}</p>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;