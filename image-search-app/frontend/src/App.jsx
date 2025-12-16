import { useState, useMemo } from 'react';
import { Search } from 'lucide-react';
import { useImages } from './hooks/useImages';
import ImageCard from './components/ImageCard';
import './index.css';

function App() {
  const { images, loading, error } = useImages();
  const [searchTerm, setSearchTerm] = useState('');

  const filteredImages = useMemo(() => {
    if (!searchTerm) return images;
    const lowerTerm = searchTerm.toLowerCase();
    return images.filter(img => (img?.name || '').toLowerCase().includes(lowerTerm));
  }, [images, searchTerm]);

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>Image Search</h1>
        <div className="search-bar">
          <Search className="search-icon" size={20} />
          <input
            type="text"
            placeholder="Search images..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="search-input"
          />
        </div>
        <div className="stats">
          {filteredImages.length} result{filteredImages.length !== 1 ? 's' : ''} found
        </div>
      </header>

      <main className="image-grid">
        {loading && <div className="loading-state">Loading images...</div>}
        {error && <div className="error-state">Error: {error}</div>}

        {!loading && !error && filteredImages.length === 0 && (
          <div className="empty-state">No images found matching "{searchTerm}"</div>
        )}

        {!loading && !error && filteredImages.map((img) => (
          <ImageCard key={img.key || img.name} image={img} />
        ))}
      </main>
    </div>
  );
}

export default App;
