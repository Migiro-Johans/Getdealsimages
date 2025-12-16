import { useState, useEffect } from 'react';
import { getSupabaseClient } from '../lib/supabaseClient';

const IMAGE_SOURCE = (import.meta.env.VITE_IMAGE_SOURCE || 'backend').toLowerCase();
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000/api/images';

const SUPABASE_BUCKET = import.meta.env.VITE_SUPABASE_BUCKET;
const SUPABASE_PREFIX = (import.meta.env.VITE_SUPABASE_PREFIX || '').replace(/^\//, '');

function joinPrefix(prefix, name) {
    if (!prefix) return name;
    if (prefix.endsWith('/')) return `${prefix}${name}`;
    return `${prefix}/${name}`;
}

export const useImages = () => {
    const [images, setImages] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const fetchImages = async () => {
            try {
                if (IMAGE_SOURCE === 'supabase') {
                    if (!SUPABASE_BUCKET) {
                        throw new Error('Missing VITE_SUPABASE_BUCKET');
                    }

                    const supabase = getSupabaseClient();

                    const { data, error: listError } = await supabase
                        .storage
                        .from(SUPABASE_BUCKET)
                        .list(SUPABASE_PREFIX || '', { limit: 1000, offset: 0 });

                    if (listError) {
                        throw new Error(listError.message);
                    }

                    const items = (data || [])
                        .filter((obj) => obj && obj.name)
                        .map((obj) => {
                            const key = joinPrefix(SUPABASE_PREFIX, obj.name);
                            const { data: publicData } = supabase
                                .storage
                                .from(SUPABASE_BUCKET)
                                .getPublicUrl(key);

                            return {
                                name: obj.name,
                                key,
                                url: publicData.publicUrl,
                            };
                        });

                    setImages(items);
                } else {
                    const response = await fetch(API_BASE_URL);
                    if (!response.ok) {
                        throw new Error('Failed to fetch images');
                    }
                    const data = await response.json();
                    
                    const normalized = Array.isArray(data)
                        ? data.map((item) => {
                            if (typeof item === 'string') {
                                return { name: item, url: `http://127.0.0.1:5000/images/${item}` };
                            }
                            return item;
                        })
                        : [];

                    setImages(normalized);
                }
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
