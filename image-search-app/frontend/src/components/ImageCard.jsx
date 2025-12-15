import React, { useState } from 'react';

const ImageCard = ({ filename }) => {
    const [loaded, setLoaded] = useState(false);
    const imageUrl = `http://127.0.0.1:5000/images/${filename}`;

    return (
        <div className="image-card">
            <div className={`image-container ${loaded ? 'loaded' : 'loading'}`}>
                <img
                    src={imageUrl}
                    alt={filename}
                    loading="lazy"
                    onLoad={() => setLoaded(true)}
                />
            </div>
            <div className="image-info">
                <span className="image-name" title={filename}>{filename}</span>
            </div>
        </div>
    );
};

export default ImageCard;
