-- ======================================================================
-- TIRTHA — SUPABASE POSTGRESQL SCHEMA & SEED SCRIPT
-- Copy and paste this into your Supabase Dashboard -> SQL Editor -> Run
-- ======================================================================

-- 1. ARTISANS TABLE
CREATE TABLE IF NOT EXISTS public.artisans (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    location TEXT NOT NULL,
    craft TEXT NOT NULL,
    experience_years INT DEFAULT 10,
    monthly_capacity INT DEFAULT 60,
    languages TEXT[] DEFAULT '{"Telugu", "Hindi"}',
    sample_product_price NUMERIC DEFAULT 850.0,
    rating NUMERIC DEFAULT 4.9,
    story TEXT,
    skills TEXT[] DEFAULT '{}',
    avatar_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- 2. PRODUCTS TABLE
CREATE TABLE IF NOT EXISTS public.products (
    id TEXT PRIMARY KEY,
    artisan_id TEXT REFERENCES public.artisans(id) ON DELETE SET NULL,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    language TEXT DEFAULT 'telugu',
    original_transcript TEXT,
    english_translation TEXT,
    description TEXT,
    description_hindi TEXT,
    facts JSONB DEFAULT '{}'::jsonb,
    price_recommended NUMERIC DEFAULT 850.0,
    enhanced_image_url TEXT,
    raw_image_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- 3. BUYER REQUIREMENTS TABLE
CREATE TABLE IF NOT EXISTS public.buyer_requirements (
    id TEXT PRIMARY KEY,
    buyer_id TEXT,
    buyer_name TEXT NOT NULL,
    product_query TEXT NOT NULL,
    category TEXT NOT NULL,
    quantity_required INT NOT NULL,
    max_unit_budget NUMERIC NOT NULL,
    required_timeline_days INT DEFAULT 30,
    preferred_location TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- 4. CONTACT INQUIRIES TABLE
CREATE TABLE IF NOT EXISTS public.contact_inquiries (
    id TEXT PRIMARY KEY,
    buyer_id TEXT,
    buyer_name TEXT NOT NULL,
    buyer_email TEXT,
    buyer_phone TEXT,
    artisan_id TEXT,
    artisan_name TEXT,
    product_name TEXT,
    quantity INT,
    proposed_unit_price NUMERIC,
    message TEXT,
    status TEXT DEFAULT 'pending_artisan_consent',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- Enable Row Level Security (RLS) & Allow Read/Write
ALTER TABLE public.artisans ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.products ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.buyer_requirements ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.contact_inquiries ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow public read access on artisans" ON public.artisans FOR SELECT USING (true);
CREATE POLICY "Allow public insert on artisans" ON public.artisans FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public read access on products" ON public.products FOR SELECT USING (true);
CREATE POLICY "Allow public insert on products" ON public.products FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public read access on buyer_requirements" ON public.buyer_requirements FOR SELECT USING (true);
CREATE POLICY "Allow public insert on buyer_requirements" ON public.buyer_requirements FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public read access on contact_inquiries" ON public.contact_inquiries FOR SELECT USING (true);
CREATE POLICY "Allow public insert on contact_inquiries" ON public.contact_inquiries FOR INSERT WITH CHECK (true);

-- ======================================================================
-- SEED INITIAL MASTER ARTISANS
-- ======================================================================
INSERT INTO public.artisans (id, name, location, craft, experience_years, monthly_capacity, languages, sample_product_price, rating, story, skills, avatar_url)
VALUES
('art_001', 'Rameshwaram Naidu', 'Srikakulam, Andhra Pradesh', 'Bamboo & Cane Weaving', 22, 60, '{"Telugu", "Odia"}', 850.0, 4.9, 'Master weaver specializing in traditional bamboo storage baskets and eco-friendly home utility goods.', '{"Bamboo Weaving", "Cane Splitting", "Natural Dyeing"}', 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=150&q=80'),
('art_002', 'Laxmi Devi', 'Madhubani, Bihar', 'Terracotta & Clay Pottery', 18, 90, '{"Hindi", "Maithili"}', 450.0, 4.8, 'Eighth-generation pottery artisan crafting traditional earthen water pots and hand-sculpted temple lamps.', '{"Wheel Throwing", "Clay Preparation", "Kiln Firing"}', 'https://images.unsplash.com/photo-1544005313-94ddf0286df2?auto=format&fit=crop&w=150&q=80'),
('art_003', 'Subramanian Swamy', 'Kanchipuram, Tamil Nadu', 'Handloom Silk Weaving', 28, 25, '{"Tamil", "English"}', 4200.0, 5.0, 'National awardee handloom master specializing in pure mulberry silk sarees with authentic zari borders.', '{"Jacquard Weaving", "Zari Warping", "Silk Dyeing"}', 'https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?auto=format&fit=crop&w=150&q=80'),
('art_004', 'Manjula Gowda', 'Channapatna, Karnataka', 'Channapatna Wooden Toys', 14, 120, '{"Kannada", "Telugu"}', 380.0, 4.9, 'Crafting non-toxic, vegetable-dyed traditional wooden toys certified safe for children and heritage collections.', '{"Wood Turning", "Vegetable Lacquer", "Precision Sanding"}', 'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?auto=format&fit=crop&w=150&q=80'),
('art_005', 'Faizal K.', 'Alappuzha, Kerala', 'Jute & Coir Fiber Craft', 16, 140, '{"Malayalam", "Tamil"}', 280.0, 4.7, 'Eco-friendly artisan cooperative leader producing 100% biodegradable coir mats and braided jute utility totes.', '{"Jute Braiding", "Coir Looming", "Eco Stitching"}', 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=150&q=80')
ON CONFLICT (id) DO NOTHING;

-- ======================================================================
-- 5. USER PROFILES TABLE (LINKED TO SUPABASE AUTH.USERS)
-- ======================================================================
CREATE TABLE IF NOT EXISTS public.profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email TEXT,
    full_name TEXT,
    role TEXT DEFAULT 'artisan' CHECK (role IN ('artisan', 'buyer', 'hearassist_artisan', 'admin')),
    craft_category TEXT,
    preferred_language TEXT DEFAULT 'Telugu',
    is_deaf_artisan BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own profile" ON public.profiles
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can upsert own profile" ON public.profiles
    FOR ALL USING (auth.uid() = id) WITH CHECK (auth.uid() = id);
