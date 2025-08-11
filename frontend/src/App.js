import React, { useState, useEffect } from 'react';
import { ChevronLeft, ChevronRight, Plus, Edit2, Trash2, Heart, BookOpen } from 'lucide-react';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

function App() {
  const [affirmations, setAffirmations] = useState([]);
  const [currentAffirmationIndex, setCurrentAffirmationIndex] = useState(0);
  const [gratitudeEntries, setGratitudeEntries] = useState([]);
  const [newEntry, setNewEntry] = useState('');
  const [editingEntry, setEditingEntry] = useState(null);
  const [activeTab, setActiveTab] = useState('affirmations');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAffirmations();
    fetchGratitudeEntries();
  }, []);

  const fetchAffirmations = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/affirmations`);
      const data = await response.json();
      setAffirmations(data.affirmations);
    } catch (error) {
      console.error('Error fetching affirmations:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchGratitudeEntries = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/gratitude`);
      const data = await response.json();
      setGratitudeEntries(data);
    } catch (error) {
      console.error('Error fetching gratitude entries:', error);
    }
  };

  const nextAffirmation = () => {
    setCurrentAffirmationIndex((prev) => 
      prev === affirmations.length - 1 ? 0 : prev + 1
    );
  };

  const prevAffirmation = () => {
    setCurrentAffirmationIndex((prev) => 
      prev === 0 ? affirmations.length - 1 : prev - 1
    );
  };

  const addGratitudeEntry = async () => {
    if (!newEntry.trim()) return;

    try {
      const response = await fetch(`${BACKEND_URL}/api/gratitude`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          text: newEntry,
          date: new Date().toISOString()
        }),
      });

      if (response.ok) {
        setNewEntry('');
        fetchGratitudeEntries();
      }
    } catch (error) {
      console.error('Error adding gratitude entry:', error);
    }
  };

  const updateGratitudeEntry = async (id, text) => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/gratitude/${id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          text: text,
        }),
      });

      if (response.ok) {
        setEditingEntry(null);
        fetchGratitudeEntries();
      }
    } catch (error) {
      console.error('Error updating gratitude entry:', error);
    }
  };

  const deleteGratitudeEntry = async (id) => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/gratitude/${id}`, {
        method: 'DELETE',
      });

      if (response.ok) {
        fetchGratitudeEntries();
      }
    } catch (error) {
      console.error('Error deleting gratitude entry:', error);
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      weekday: 'long',
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-amber-50 via-orange-50 to-rose-50 flex items-center justify-center">
        <div className="animate-pulse text-2xl text-amber-600 font-medium">Loading your daily inspiration...</div>
      </div>
    );
  }

  const currentAffirmation = affirmations[currentAffirmationIndex];

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 via-orange-50 to-rose-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-sm shadow-sm sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold text-center bg-gradient-to-r from-amber-600 to-rose-600 bg-clip-text text-transparent">
            Daily Affirmation & Gratitude Journal
          </h1>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="max-w-6xl mx-auto px-4 py-6">
        <div className="flex justify-center mb-8">
          <div className="bg-white/70 backdrop-blur-sm rounded-full p-2 shadow-lg">
            <button
              onClick={() => setActiveTab('affirmations')}
              className={`px-6 py-3 rounded-full font-medium transition-all duration-300 flex items-center gap-2 ${
                activeTab === 'affirmations'
                  ? 'bg-amber-500 text-white shadow-md'
                  : 'text-amber-700 hover:bg-amber-100'
              }`}
            >
              <Heart className="w-4 h-4" />
              Affirmations
            </button>
            <button
              onClick={() => setActiveTab('gratitude')}
              className={`px-6 py-3 rounded-full font-medium transition-all duration-300 flex items-center gap-2 ${
                activeTab === 'gratitude'
                  ? 'bg-rose-500 text-white shadow-md'
                  : 'text-rose-700 hover:bg-rose-100'
              }`}
            >
              <BookOpen className="w-4 h-4" />
              Gratitude Journal
            </button>
          </div>
        </div>

        {/* Affirmations Section */}
        {activeTab === 'affirmations' && (
          <div className="max-w-4xl mx-auto">
            <div className="relative">
              <div 
                className="affirmation-card bg-white/90 backdrop-blur-sm rounded-3xl shadow-xl p-12 text-center min-h-96 flex items-center justify-center"
                style={{
                  backgroundImage: `linear-gradient(rgba(255,255,255,0.9), rgba(255,255,255,0.9)), url('https://images.unsplash.com/photo-1506126613408-eca07ce68773?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1Nzl8MHwxfHNlYXJjaHwxfHxtZWRpdGF0aW9ufGVufDB8fHx8MTc1NDkxNzY3MHww&ixlib=rb-4.1.0&q=85')`,
                  backgroundSize: 'cover',
                  backgroundPosition: 'center'
                }}
              >
                <div>
                  <p className="text-2xl md:text-3xl font-light text-gray-800 leading-relaxed mb-6 italic">
                    "{currentAffirmation?.text}"
                  </p>
                  <div className="text-sm uppercase tracking-wider text-amber-600 font-medium">
                    {currentAffirmation?.category}
                  </div>
                </div>
              </div>

              {/* Navigation Buttons */}
              <button
                onClick={prevAffirmation}
                className="absolute left-4 top-1/2 -translate-y-1/2 bg-white/80 hover:bg-white shadow-lg rounded-full p-3 transition-all duration-300 hover:shadow-xl"
              >
                <ChevronLeft className="w-6 h-6 text-gray-700" />
              </button>
              <button
                onClick={nextAffirmation}
                className="absolute right-4 top-1/2 -translate-y-1/2 bg-white/80 hover:bg-white shadow-lg rounded-full p-3 transition-all duration-300 hover:shadow-xl"
              >
                <ChevronRight className="w-6 h-6 text-gray-700" />
              </button>
            </div>

            {/* Affirmation Indicators */}
            <div className="flex justify-center mt-8">
              <div className="flex gap-2">
                {affirmations.map((_, index) => (
                  <button
                    key={index}
                    onClick={() => setCurrentAffirmationIndex(index)}
                    className={`w-3 h-3 rounded-full transition-all duration-300 ${
                      index === currentAffirmationIndex
                        ? 'bg-amber-500 scale-125'
                        : 'bg-gray-300 hover:bg-amber-300'
                    }`}
                  />
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Gratitude Journal Section */}
        {activeTab === 'gratitude' && (
          <div className="max-w-4xl mx-auto">
            {/* Add New Entry */}
            <div className="bg-white/90 backdrop-blur-sm rounded-3xl shadow-xl p-8 mb-8">
              <h2 className="text-2xl font-semibold text-gray-800 mb-6 text-center">
                What are you grateful for today?
              </h2>
              <div className="flex gap-4">
                <textarea
                  value={newEntry}
                  onChange={(e) => setNewEntry(e.target.value)}
                  placeholder="I am grateful for..."
                  className="flex-1 p-4 border border-gray-200 rounded-2xl focus:ring-2 focus:ring-rose-400 focus:border-transparent resize-none"
                  rows="3"
                />
                <button
                  onClick={addGratitudeEntry}
                  disabled={!newEntry.trim()}
                  className="bg-rose-500 hover:bg-rose-600 disabled:bg-gray-300 text-white p-4 rounded-2xl transition-colors duration-300 flex items-center justify-center"
                >
                  <Plus className="w-6 h-6" />
                </button>
              </div>
            </div>

            {/* Gratitude Entries */}
            <div className="space-y-6">
              {gratitudeEntries.map((entry) => (
                <div
                  key={entry.id}
                  className="bg-white/90 backdrop-blur-sm rounded-2xl shadow-lg p-6 hover:shadow-xl transition-shadow duration-300"
                >
                  <div className="flex justify-between items-start mb-4">
                    <div className="text-sm text-gray-500">
                      {formatDate(entry.date)}
                    </div>
                    <div className="flex gap-2">
                      <button
                        onClick={() => setEditingEntry(entry.id)}
                        className="text-gray-400 hover:text-blue-500 transition-colors p-1"
                      >
                        <Edit2 className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => deleteGratitudeEntry(entry.id)}
                        className="text-gray-400 hover:text-red-500 transition-colors p-1"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                  
                  {editingEntry === entry.id ? (
                    <div className="flex gap-4">
                      <textarea
                        defaultValue={entry.text}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter' && e.ctrlKey) {
                            updateGratitudeEntry(entry.id, e.target.value);
                          } else if (e.key === 'Escape') {
                            setEditingEntry(null);
                          }
                        }}
                        className="flex-1 p-3 border border-gray-200 rounded-xl focus:ring-2 focus:ring-rose-400 focus:border-transparent resize-none"
                        rows="2"
                        autoFocus
                      />
                      <button
                        onClick={(e) => {
                          const textarea = e.target.closest('.flex').querySelector('textarea');
                          updateGratitudeEntry(entry.id, textarea.value);
                        }}
                        className="bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded-xl transition-colors"
                      >
                        Save
                      </button>
                      <button
                        onClick={() => setEditingEntry(null)}
                        className="bg-gray-500 hover:bg-gray-600 text-white px-4 py-2 rounded-xl transition-colors"
                      >
                        Cancel
                      </button>
                    </div>
                  ) : (
                    <p className="text-gray-800 leading-relaxed">{entry.text}</p>
                  )}
                </div>
              ))}

              {gratitudeEntries.length === 0 && (
                <div className="text-center py-12">
                  <div className="text-gray-400 mb-4">
                    <BookOpen className="w-16 h-16 mx-auto" />
                  </div>
                  <p className="text-gray-600 text-lg">
                    Your gratitude journey starts here. Add your first entry above!
                  </p>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;