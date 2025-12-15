import { useState, useEffect } from 'react';

const API_BASE_URL = 'http://127.0.0.1:5000/api/images'; // Adjust if backend runs elsewhere

export const useImages = () => {
    const [images, setImages] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const fetchImages = async () => {
            try {
                const response = await fetch(API_BASE_URL);
                if (!response.ok) {
                    throw new Error('Failed to fetch images');
                }
                const data = await response.json();
                setImages(data);
                setLoading(false);
            } catch (err) {
                console.error(err);
                setError(err.message);
                setLoading(false);
            }
        };

        fetchImages();
    }, []);

    return { images, loading, error };
};
