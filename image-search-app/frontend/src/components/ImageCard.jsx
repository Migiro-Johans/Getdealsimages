import React, { useState } from 'react';

const ImageCard = ({ image }) => {
    const [loaded, setLoaded] = useState(false);
    const imageUrl = image?.url;
    const filename = image?.name;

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
