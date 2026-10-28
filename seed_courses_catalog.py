import os
from app import create_app
from models import db, Course, Department, User

def seed():
    app = create_app()
    with app.app_context():
        print("Clearing existing courses...")
        Course.query.delete()
        db.session.commit()
        
        superadmin = User.query.filter_by(role='superadmin').first()
        admin_id = superadmin.id if superadmin else 1
        
        # Helper to get department ID
        def get_dept(code):
            dept = Department.query.filter_by(code=code).first()
            if not dept:
                print(f"Warning: Department with code {code} not found.")
                return None
            return dept.id

        courses_data = [
            # IT Department (IT)
            {
                'title': 'Web Designing & Development',
                'duration': '6 Months (2 Semester)',
                'registration_fee': 2000,
                'fee': 36000,
                'outline': 'HTML | CSS | Bootstrap | JAVASCRIPT | MYSQL | PHP | UPLOADING WEBSITE | CPANEL (Back End)',
                'description': 'Complete Web Designing and Development course covering both Frontend and Backend tools.',
                'dept_code': 'IT'
            },
            {
                'title': 'WordPress Development',
                'duration': '2 Months',
                'registration_fee': 2000,
                'fee': 30000,
                'outline': 'Working On Plugin & Themes | Domain, Hosting, cPanel',
                'description': 'Learn how to build responsive websites, blogs, and online stores with WordPress.',
                'dept_code': 'IT'
            },
            {
                'title': 'Programming Languages',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 38000,
                'outline': 'C++ | Java | PHP | Python (Any One)',
                'description': 'Master core programming languages of your choice to start your coding journey.',
                'dept_code': 'IT'
            },
            {
                'title': 'Python Programming Masterclass',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 45000,
                'outline': 'Introduction | Basic Syntax and Data Types | Control Flow | Data Structure | Functions | OOP | File Handling | Error Handling | Modules & Libraries',
                'description': 'Go from beginner to advanced Python coder with real-world programs and libraries.',
                'dept_code': 'IT'
            },
            {
                'title': 'AI & Machine Learning',
                'duration': '6 Months (2 Semesters)',
                'registration_fee': 2000,
                'fee': 45000,
                'outline': '1st Sem: Introduction, Python for AI, AI prompting, Generative AI, Google AI, prompt engineering. 2nd Sem: Machine Learning basics & advance, Deep Learning, Neural networking, Datasets, AI model training.',
                'description': 'Advanced course focusing on Artificial Intelligence, Machine Learning, Deep Learning, and AI prompting.',
                'dept_code': 'IT'
            },
            {
                'title': 'Cyber Security & Ethical Hacking',
                'duration': '6 Months (2 Semesters)',
                'registration_fee': 2000,
                'fee': 45000,
                'outline': '1st Sem: Cyber security, Networks, Ethical Hacking, Web & Mobile payload hacking, session hacking, SQL injection, Dvwa, Google dorks. 2nd Sem: Wifi spoofing, session hijacking, cookies stealing, Security Tools.',
                'description': 'Protect systems and networks against modern cyber risks with ethical hacking methodologies.',
                'dept_code': 'IT'
            },
            {
                'title': 'Data Analytics',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 45000,
                'outline': 'Introduction | MS Excel (Basic to Advance) | SQL | Python for Data Analysis | Data Visualization | Statistics for Data Analysis | Real World Projects | Portfolio Building',
                 'description': 'Analyze, interpret, and present complex business data using Excel, SQL, and Python.',
                'dept_code': 'IT'
            },
            {
                'title': 'Data Entry Course',
                'duration': '2 Months',
                'registration_fee': 2000,
                'fee': 22000,
                'outline': 'Ms. Word | Advance Excel | Accounting Software',
                'description': 'Learn professional data entry operations, formatting, sheets, and administrative support.',
                'dept_code': 'COMP'
            },
            {
                'title': 'Advance Excel',
                'duration': '2 Months',
                'registration_fee': 2000,
                'fee': 19000,
                'outline': 'Fiscal Year Complete Account Management & Formulas',
                'description': 'Master advanced spreadsheets, formulas, financial modeling, and pivot tables.',
                'dept_code': 'COMP'
            },
            {
                'title': 'Power BI Dashboard Design',
                'duration': '2 Months',
                'registration_fee': 2000,
                'fee': 25000,
                'outline': 'Introduction | Data Import & Transformation | Data Modeling | DAX | Data Visualization | Dashboard Design | Power BI Service | Project',
                'description': 'Import, transform, and visualize large scale business data into beautiful interactive dashboards.',
                'dept_code': 'IT'
            },
            {
                'title': 'Video Editing + YouTube Mastery',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 33000,
                'outline': 'ADOBE PREMIERE | ADOBE AFTER EFFECTS | CANVA | GOOGLE ANALYTICS + MONETIZATION KEY ROLES',
                'description': 'Complete video production and channel scaling course including premiere and after effects.',
                'dept_code': 'PHOTO'
            },
            {
                'title': 'Cloud Computing & DevOps',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 45000,
                'outline': 'Introduction | AWS Basics | DevOps introduction | Version Control with Git & GitHub | Linux CommandLine | CI / CD | Docker | Monitoring & Logging',
                'description': 'Build, deploy, and maintain robust cloud infrastructure using modern DevOps tools.',
                'dept_code': 'IT'
            },

            # Computer & DIT Course (COMP)
            {
                'title': 'DIT (Basic & Certificate)',
                'duration': '6 Months (2 Semesters)',
                'registration_fee': 2000,
                'fee': 27000,
                'outline': 'Typing (Eng & Urdu) | In page | Ms Word | Ms Excel | Ms Power Point | Ms Publisher | Ms Access | Canva | ADV Excel | Google Sheet | Internet | G Drive | E-Mail | Software & Window Installation',
                'description': 'Semester-based basic Diploma in Information Technology focusing on office tools and operations.',
                'dept_code': 'COMP'
            },
            {
                'title': 'C.I.T (Certificate in IT)',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 18500,
                'outline': 'Typing (Eng & Urdu) | In page | Ms Word | Ms Excel | Ms Power Point | Ms Publisher | Internet | G Drive | E-Mail | Software & Window Installation',
                'description': 'Get certified in core IT operations, professional typing, and Windows systems.',
                'dept_code': 'COMP'
            },
            {
                'title': 'Typing & Shorthand',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 16500,
                'outline': 'Typing | Shorthand Outlines & Practical Speed Building',
                'description': 'Improve your keying speed and master standard shorthand patterns for office roles.',
                'dept_code': 'COMP'
            },

            # Digital Marketing (DIGIMKT)
            {
                'title': 'Digital Marketing Specialist',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 42000,
                'outline': 'Canva Design | Social Media Marketing | Meta Business | Ads Manager | WordPress Basics | Facebook Pixel | Google Ads | SEO Basics',
                'description': 'Run high-performing digital marketing and ad campaigns to increase brand reach.',
                'dept_code': 'DIGIMKT'
            },
            {
                'title': 'SEO (Search Engine Optimization)',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 18000,
                'outline': 'On Page SEO | Off Page SEO | Technical SEO & Indexing',
                'description': 'Optimize websites to rank higher on search engines and attract organic web traffic.',
                'dept_code': 'DIGIMKT'
            },
            {
                'title': 'Google AdSense Monetization',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 13000,
                'outline': 'Google AdSense Account Creation | Ad Placement & Optimization | Content Strategy | Traffic Generation | AdSense Policy | Earnings & Payments',
                'description': 'Learn how to monetize blogs, websites, and content channels with Google AdSense.',
                'dept_code': 'DIGIMKT'
            },

            # E-Commerce (ECOM)
            {
                'title': 'Amazon E-Commerce',
                'duration': '2 Months',
                'registration_fee': 2000,
                'fee': 36000,
                'outline': 'Introduction | Product Research | Tools | Store Creation | Amazon FBA Process | Product Sourcing | Product Listing | Difference Between PL, MPL, Wholesale',
                'description': 'Sell products globally using Amazon FBA, Private Label, or Wholesale models.',
                'dept_code': 'ECOM'
            },
            {
                'title': 'Shopify Dropshipping',
                'duration': '2 Months',
                'registration_fee': 2000,
                'fee': 36000,
                'outline': 'Create Shopify Account | Explore Shopify Admin | Customize Theme | Add Products | Configure Settings | Test Store | Pixels Connection | Add Campaigns | Dropshipping',
                'description': 'Launch a complete dropshipping store with Shopify and start selling online.',
                'dept_code': 'ECOM'
            },
            {
                'title': 'eBay Seller Course',
                'duration': '2 Months',
                'registration_fee': 2000,
                'fee': 36000,
                'outline': 'Introduction to eBay | Seller Account Setup | Supplier & Sourcing | Order Fulfillment | Customer Service & Returns',
                'description': 'Setup your eBay seller storefront, source products, and manage order fulfillment.',
                'dept_code': 'ECOM'
            },
            {
                'title': 'Etsy Print on Demand',
                'duration': '2 Months',
                'registration_fee': 2000,
                'fee': 36000,
                'outline': 'Introduction to Etsy | Seller Account Setup | Niche & Product Research | Listing Creation & SEO | Etsy Marketing & Promotion | Selling Digital Products | Print on Demand',
                'description': 'Master Print on Demand and sell unique digital items on the Etsy marketplace.',
                'dept_code': 'ECOM'
            },

            # 2D/3D & Graphic Designing (GRAPHIC)
            {
                'title': '2D/3D Graphic Designing',
                'duration': '6 Months (2 Semesters)',
                'registration_fee': 2000,
                'fee': 29000,
                'outline': 'Coral Draw | Adobe Photoshop | Adobe Illustrator | In page | Adobe InDesign | Adobe Premiere | Adobe After effects | PROJECT | Latest Software with Installation',
                'description': 'Semester-based course for professional graphic designing, layout design, and branding.',
                'dept_code': 'GRAPHIC'
            },
            {
                'title': 'Autodesk Maya 3D',
                'duration': '6 Months (2 Semesters)',
                'registration_fee': 2000,
                'fee': 43000,
                'outline': 'Robotic Animation | Architect Words | House Architect | Robotic Animation | Tools | Plans | 3D Animation',
                'description': 'Professional 3D assets, rendering, texturing, and character animation with Autodesk Maya.',
                'dept_code': 'GRAPHIC'
            },
            {
                'title': '3D Animation',
                'duration': '6 Months (2 Semesters)',
                'registration_fee': 2000,
                'fee': 45000,
                'outline': 'Adobe Character Animator | iClone | Movie Storm | Character Creator',
                'description': 'Master digital character styling, rigging, and voice sync with industry tools.',
                'dept_code': 'GRAPHIC'
            },
            {
                'title': '3D Studio Max',
                'duration': '6 Months (2 Semesters)',
                'registration_fee': 2000,
                'fee': 39000,
                'outline': 'Advance Interior and Exterior Design | Plaza | Masjid | Ground 3D Planning',
                'description': 'Model and render premium interior plans, architectural buildings, and terrains.',
                'dept_code': 'GRAPHIC'
            },
            {
                'title': 'AutoCAD 2D & 3D',
                'duration': '6 Months (2 Semesters)',
                'registration_fee': 2000,
                'fee': 40000,
                'outline': 'Interior and Exterior Design | Floors Plans 5 Marla Plaza, 10 Marla 3D Basic',
                'description': 'Master precise engineering drafting, architectural drawings, and layout plans.',
                'dept_code': 'GRAPHIC'
            },
            {
                'title': 'Sketch Up',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 40000,
                'outline': 'SketchUp Interface & Basic Tools | 2D to 3D Modeling | Groups, Components & Tags | Materials, Textures & Lighting | Final Project',
                'description': 'Quickly model interior spaces and external structures in 3D using SketchUp.',
                'dept_code': 'GRAPHIC'
            },
            {
                'title': 'Lumion 3D Rendering',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 40000,
                'outline': 'Lumion Interface & Navigation | Importing 3D Models | Materials, Objects & Environment Setup | Lighting, Effects & Rendering | Walkthrough Animations',
                'description': 'Render highly realistic architectural walk-through videos and outdoor environments.',
                'dept_code': 'GRAPHIC'
            },
            {
                'title': 'Primavera Project Planner',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 25000,
                'outline': 'Introduction to Project Planning and Scheduling using Primavera, Creating, Managing, and Monitoring Projects in Primavera',
                'description': 'Professional certification for scheduling, monitoring, and budgeting engineering projects.',
                'dept_code': 'GRAPHIC'
            },
            {
                'title': 'Revit BIM Course',
                'duration': '6 Months (2 Semesters)',
                'registration_fee': 2000,
                'fee': 40000,
                'outline': 'Introduction to Building Information Modeling (BIM) and Revit Interface, Creating Architectural Designs, 3D Models, and Construction Documentation',
                'description': 'Professional BIM workflow, structural layouts, and material scheduling using Autodesk Revit.',
                'dept_code': 'GRAPHIC'
            },

            # Creative Art & Craft (ART)
            {
                'title': 'Art & Craft (Junior & Senior)',
                'duration': '6 Months',
                'registration_fee': 3000,
                'fee': 60000,
                'outline': 'Month 1: Basic Drawing & Sketching. Month 2: Clay Art & Crafts. Month 3: Cartoon Drawing & Mini Projects. Month 4: Advanced Shading & Canvas Painting. Month 5: DIY Room Decor & Recycling. Month 6: Art Portfolio & Exhibition.',
                'description': 'Comprehensive hands-on creative course for young minds to develop drawing, clay molding, and craft skills.',
                'dept_code': 'ART'
            },
            {
                'title': 'Fabric Painting Professional',
                'duration': '2 Months',
                'registration_fee': 2000,
                'fee': 15000,
                'outline': 'Principles of art & design | Colour schemes | Tracing & Drawing on fabric | Block printing | Ironing & Washing | Selling artwork',
                'description': 'Master the commercial skills of block printing, fabric painting, and texture applications.',
                'dept_code': 'ART'
            },
            {
                'title': 'Pencil Sketching & Oil Painting',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 30000,
                'outline': 'Basic: Principles of Drawing, Pencil Drawing, Sketching, Object Cartoons. Advanced: Dry & Wet Paintings, Canvas Art, Oil Painting, Portraits.',
                'description': 'Master portrait drawing, sketching, and canvas painting with watercolors and oil paints.',
                'dept_code': 'ART'
            },
            {
                'title': 'Candle Making Workshop',
                'duration': '15 Days',
                'registration_fee': 2000,
                'fee': 10000,
                'outline': 'Candle Crafting Mastery | Wax Creations | Glow & Scent Workshop | Handcrafted Studio | Flame & Fragrance Academy | Decor Course',
                'description': 'Learn to melt, mold, scent, and style decorative wax candles for commercial sale.',
                'dept_code': 'ART'
            },
            {
                'title': 'Resin Art Course',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 15000,
                'outline': 'Key chains | Jewellery | Trays | Coasters | Bangles | Bowls | Wall hangings | Resin Frames',
                'description': 'Create stunning transparent jewelry, coaster sets, and resin trays with modern curing tools.',
                'dept_code': 'ART'
            },
            {
                'title': 'Diploma in Art & Design',
                'duration': '6 Months (2 Semesters)',
                'registration_fee': 2000,
                'fee': 48000,
                'outline': 'Fundamentals of Art | Sketching & Observation | Color Theory | Creative Composition | Mixed Media | Figure Drawing | Portrait | Final Project & Portfolio',
                'description': 'A complete semester-based fine arts training course covering classic styles, layouts, and exhibitions.',
                'dept_code': 'ART'
            },

            # Cooking & Culinary Arts (COOK)
            {
                'title': 'Baking Course (Basic to Advance)',
                'duration': '2 Months',
                'registration_fee': 3000,
                'fee': 72000,
                'outline': 'Basic Sponges, Pineapple/Red Velvet/Three Milk Cakes | No-Bake Cakes, Chocolate Mousse | Bakery Style Mix Biscuits, Cinnamon Rolls, Fondant Cakes | Bread Loaf, Muffins, Apple Pie, Croissants',
                'description': 'Learn commercial baking, pastry decoration, pastries, and custom fondant scaling.',
                'dept_code': 'COOK'
            },
            {
                'title': 'Fast Food Course',
                'duration': '6 Weeks',
                'registration_fee': 3000,
                'fee': 55500,
                'outline': 'Tikka Pizza, Crown Crust Pizza, Fried Wings, Drum Sticks, Nuggets, Shawarma, Peri Peri Wings, Mozzarella Sticks, Pesto Bites, Sandwiches, Burgers, Wraps, Rolls',
                'description': 'Learn commercial commercial fast food styling, frying, baking, and menu planning.',
                'dept_code': 'COOK'
            },
            {
                'title': 'Chef Course (Commercial & Internatonal)',
                'duration': '6 Months (2 Semesters)',
                'registration_fee': 3000,
                'fee': 155000,
                'outline': 'Sauces (Pizza, Mayo Garlic, Bechamel, etc.) | Pakistani: Handi, Biryani, Nihari, Karahi, Seekh Kabab | Fast Food: Zinger, Broast, Hot Dog | Continental: Macaroni, Lasagna, Alfredo Pasta, Steak | Italian | Beverages & Salads',
                'description': 'Professional commercial kitchen program covering global cuisines, baking, and plating.',
                'dept_code': 'COOK'
            },

            # Beautician & Skincare (BEAUTY)
            {
                'title': 'Self Grooming Course',
                'duration': '1 Month',
                'registration_fee': 3000,
                'fee': 25500,
                'outline': 'Threading | Plucking | Hair Styling | Herbal Facial | Party Makeup | Day/Night Makeup | Trimming | Self-Pedicure | Self-Manicure',
                'description': 'Learn self styling, personal skin care, daily makeup, and home salon procedures.',
                'dept_code': 'BEAUTY'
            },
            {
                'title': 'Hair Cutting & Hair Styling',
                'duration': '1 Month',
                'registration_fee': 3000,
                'fee': 38500,
                'outline': 'Latest Hair Styles | Shaggy Cutting | Layer Cutting | Vage Cutting | U-Cut | Front Cutting | Step Cutting | French Cutting | Cap Cutting',
                'description': 'Master the top commercial hair cutting techniques and modern styling for salon clients.',
                'dept_code': 'BEAUTY'
            },
            {
                'title': 'Hair Streaking Course',
                'duration': '1 Month',
                'registration_fee': 3000,
                'fee': 54000,
                'outline': 'Highlights & Lowlights | Balayage | Ash Blonde Balayage | Border Ombre | Crown Red Streaking | Bleach-Free Streaking | Direct Lifting Color | Bleach-Free Balayage',
                'description': 'Master professional coloring, ombre tones, highlights, and safe chemical processes.',
                'dept_code': 'BEAUTY'
            },
            {
                'title': 'Professional Makeup Course',
                'duration': '2 Months',
                'registration_fee': 3000,
                'fee': 68000,
                'outline': 'Smokey Makeup | Night Makeup | Party Makeup | Shimmer Bridal Makeup | Walima Makeup | Engagement Makeup | Nikah Makeup | Day/Night Makeup | Bridal Makeup',
                'description': 'Become a certified makeup artist covering bridal, party, smokey, and classic looks.',
                'dept_code': 'BEAUTY'
            },
            {
                'title': 'Beautician Course (Standard)',
                'duration': '3 Months',
                'registration_fee': 3000,
                'fee': 62500,
                'outline': 'Threading | Full Face Threading | Face Hot Wax | Mani Pedicure | Bleach | Whitening Bleach | Skin Polish | Cleansing | Hair Ironing | Layer Setting Blow Dryer | Hair Styles | Cutting & Makeup',
                'description': 'Master core salon services including skin prep, facials, waxing, styling, and makeup.',
                'dept_code': 'BEAUTY'
            },
            {
                'title': 'Beautician Diploma',
                'duration': '1 Year (4 Semesters)',
                'registration_fee': 3000,
                'fee': 58000,
                'outline': 'Sem 1: Hair Professional Treatment (Skin Glow, Whitening Bleach, Facials). Sem 2: Hair Glose (3D Color, Streaking, Curls). Sem 3: Hair Bleach Wash (Color techniques, styling). Sem 4: Makeup, Chemicals, Nails & Hydra.',
                'description': 'The ultimate, comprehensive beautician diploma for complete salon training.',
                'dept_code': 'BEAUTY'
            },

            # Acrylic Nails & Eyelash Art (NAILS)
            {
                'title': 'Acrylic Nails & Art',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 50000,
                'outline': 'Product Knowledge | Client Consultation | Nail Shaping | Electric Drill | Nail Refills | Safe Removal | Professional Nail Art Designs',
                'description': 'Learn professional acrylic extensions, shaping, drill usage, and modern nail art.',
                'dept_code': 'NAILS'
            },
            {
                'title': 'Hair Extensions Course',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 50000,
                'outline': 'Product Knowledge & Hair Types | Safety | Tape-In, Clip-In, Micro Ring & Keratin Fusion | Application Techniques | Cutting, Blending & Styling | Safe Removal | Aftercare',
                'description': 'Master all methods of extensions, micro-rings, and keratin bonding safely.',
                'dept_code': 'NAILS'
            },
            {
                'title': 'Eyelash Extensions Course',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 50000,
                'outline': 'Health & Safety | Natural Lash Anatomy | Tools | Extension Techniques (Classic, Hybrid, Volume, Mega Volume) | Live Demo | Custom Shaping | Client Consultation & Mapping',
                'description': 'Certified eyelash styling, volume mapping, isolation, and safe bonding techniques.',
                'dept_code': 'NAILS'
            },
            {
                'title': 'Hydra Facial Specialist',
                'duration': '2 Weeks',
                'registration_fee': 2000,
                'fee': 50000,
                'outline': 'Skin Types & Analysis | Hydra Facial Machine | Deep Cleansing | Extraction | Hydration | Serum Infusion | LED Therapy & Cooling | Client Safety',
                'description': 'Master advanced skincare technology, extraction tools, and hydra-facial processes.',
                'dept_code': 'NAILS'
            },

            # Fashion & Textile Design (FASHION)
            {
                'title': 'Digital Fashion Designing',
                'duration': '6 Months (2 Semesters)',
                'registration_fee': 3000,
                'fee': 52000,
                'outline': 'Wilcom Embroidery Software | Adobe Illustrator for Fashion | CLO 3D (Advanced) | 3D Garment Simulation | Digital Pattern Making | Projects & Assignments',
                'description': 'Design modern apparel digitally using CLO 3D and Adobe Illustrator.',
                'dept_code': 'FASHION'
            },
            {
                'title': 'Wilcom Embroidery Design',
                'duration': '1 Year (4 Semesters)',
                'registration_fee': 3000,
                'fee': 58000,
                'outline': 'Digital Fashion | Principles | Wilcom Embroidery Software | Adobe Illustrator | CLO 3D | Pattern Making | Rendering | Digital Portfolio | Motif Creation | Stitch Types | Color Management | File Conversion',
                'description': 'Learn digitizing, vector stitching, motif styling, and industrial embroidery conversions.',
                'dept_code': 'FASHION'
            },
            {
                'title': 'Knitting Course',
                'duration': '2 Months',
                'registration_fee': 3000,
                'fee': 28000,
                'outline': 'Basic of Knitting | Stitch Patterns & Textures | Accessories | Small Creative Projects | Garments Introduction | Sweater, Gloves, Socks, Phone Cover Making',
                'description': 'Master classical knit stitches, needles, patterns, and creative custom garments.',
                'dept_code': 'FASHION'
            },
            {
                'title': 'Fashion Designing Diploma',
                'duration': '1 Year (4 Semesters)',
                'registration_fee': 3000,
                'fee': 50000,
                'outline': 'Sem 1: Fashion Foundations (Body shapes, styling, sketching). Sem 2: Technical Construction (Embroidery, bag making, drafting, western wear). Sem 3: Fashion Tech (Visual design, Canva, color theory). Sem 4: Portfolio & Final Collection.',
                'description': 'Complete, premium fashion design catalog to start your own label.',
                'dept_code': 'FASHION'
            },
            {
                'title': 'Digital Textile Design Course',
                'duration': '6 Months',
                'registration_fee': 3000,
                'fee': 90000,
                'outline': 'Digital Textile (Print & Patterns) | Repeat & Seamless Pattern Design | Vector Pattern Design | Color Theory | Floral & Geometric Design | Textile Layouts | Embroidery Digitizing',
                'description': 'Learn to design vector repeats, seamless prints, and digital textile layouts.',
                'dept_code': 'FASHION'
            },
            {
                'title': 'AI Fashion Design Course',
                'duration': '3 Months',
                'registration_fee': 3000,
                'fee': 50000,
                'outline': 'AI Fashion Designing | AI Prompt Writing | Outfit Design using AI | Color Combinations | AI Model Creation | Backgrounds & Photoshoots | Canva Content | Logo & Brand Launch',
                'description': 'The future of fashion. Create collections, models, and virtual lookbooks using AI.',
                'dept_code': 'FASHION'
            },
            {
                'title': 'Textile Designing (Traditional)',
                'duration': '6 Months',
                'registration_fee': 3000,
                'fee': 90000,
                'outline': 'Introduction to Textile | Fabric Properties | Color Theory | Block & Screen Printing | Fabric Painting | Felting | Texture Creation | Adobe Photoshop & Illustrator | Portfolio',
                'description': 'Traditional and digital printing, block colors, screen layout, and fabric painting.',
                'dept_code': 'FASHION'
            },
            {
                'title': 'Fashion & Boutique Startup',
                'duration': '6 Months',
                'registration_fee': 3000,
                'fee': 90000,
                'outline': 'Illustration Basics | Color Combinations | Stitching Techniques | Bridal, Formal & Casual Outfits | Boutique Setup | Sourcing | online Selling (Insta & FB) | Brand Launch',
                'description': 'Turn your skills into a profitable boutique business. Pricing, styling, and branding.',
                'dept_code': 'FASHION'
            },

            # Stitching & Tailoring (STITCH)
            {
                'title': 'Basic Stitching',
                'duration': '15 Days',
                'registration_fee': 2000,
                'fee': 8500,
                'outline': 'Ladies Kameez Shalwar cutting and stitching basics.',
                'description': 'Learn core sewing machine operations and classic kameez/shalwar cutting.',
                'dept_code': 'STITCH'
            },
            {
                'title': 'Ladies Dress Designing',
                'duration': '2 Months',
                'registration_fee': 2000,
                'fee': 24500,
                'outline': 'Sada/Guddi Cut/Belt Wali/Patiala Shalwar | Ladies Kameez | Open/Coat Collar/French Panel Shirts | Capri/Bell Bottom/Straight Trousers | Sada Frock | Churidar Pajama',
                'description': 'Complete ladies tailoring course focusing on multiple kameez, trouser, and neck styles.',
                'dept_code': 'STITCH'
            },
            {
                'title': 'Boutique Designing Adv',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 33000,
                'outline': 'Sada/Guddi/Belt/Patiala/Samosa/Dhoti Shalwar | Sada/Open/Coat/Double Breast/Gown/Angrakha Kameez | Pent/Bell Bottom/Pilazo/Capri/Cigarette Trousers | Umbrella Frock | Saree | Bridal Wear',
                'description': 'Advanced ladies tailoring covering complex layouts, sarees, gowns, and bridal wear.',
                'dept_code': 'STITCH'
            },
            {
                'title': 'Zari Work Specialist',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 19500,
                'outline': 'Traditional Zari work, metallic threads, outline tracing, and fabric embroidery.',
                'description': 'Traditional gold thread stitching and zardozi embellishments for bridal wear.',
                'dept_code': 'STITCH'
            },
            {
                'title': 'Machine Embroidery',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 19500,
                'outline': 'Zigzag Machine controls, floral patterns, borders, and color thread blending.',
                'description': 'Master professional machine embroidery layouts, patterns, and borders.',
                'dept_code': 'STITCH'
            },
            {
                'title': 'Hand Embroidery',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 19500,
                'outline': 'Classical stitches, shadow work, beads attachment, and trace designing.',
                'description': 'Learn traditional hand embroidery, trace creation, and mirror attachment.',
                'dept_code': 'STITCH'
            },

            # Gents Barbering & Grooming (BARBER)
            {
                'title': 'Gents Barbering & Grooming',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 52000,
                'outline': 'Threading | Shaving | Beard (Khat) | Simple Hair Cut | Fauji Cut | French Crop | Crew Cut (Full Fade) | Taper Hair Cut | Scrub | Cleansing | Hair Color',
                'description': 'Master gents hair cutting, beard styling, skin massage, and shaving styles.',
                'dept_code': 'BARBER'
            },
            {
                'title': 'Gents Barbering Professional',
                'duration': '6 Months',
                'registration_fee': 2000,
                'fee': 110000,
                'outline': 'Threading | Shaving | Beard | Hair Cut (Simple, Fauji, French, Fade) | Cleansing & Scrubs | Dhulah/Party Makeup | Facials | Keratin | Rebonding | Perming',
                'description': 'Advanced gents salon course, chemical hair treatments, facials, and wedding styling.',
                'dept_code': 'BARBER'
            },

            # Safety & Technical Courses (SAFETY)
            {
                'title': 'NEBOSH Health & Safety',
                'duration': '2 Months',
                'registration_fee': 2000,
                'fee': 55000,
                'outline': 'Introduction to Health & Safety | Workplace Hazards | Risk Assessment | Accident Prevention & Reporting | Fire Safety | HSE Laws & Regulations',
                'description': 'Internationally recognized certification in industrial health, safety, and risk assessment.',
                'dept_code': 'SAFETY'
            },
            {
                'title': 'IOSH Safety Course',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 45000,
                'outline': 'Basics of Workplace Safety | Hazard Identification | Risk Assessment | Safe Working Practices | Accident Reporting | Fire Safety Awareness',
                'description': 'Institution of Occupational Safety and Health (IOSH) course for site managers.',
                'dept_code': 'SAFETY'
            },
            {
                'title': 'Fire Safety Specialist',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 45000,
                'outline': 'Fire Basics & Causes | Fire Classes | Fire Extinguishers (Use) | Prevention Techniques | Emergency Evacuation | Detection Systems | Practical Drill',
                'description': 'Learn fire hazard prevention, extinguisher deployment, and emergency escape planning.',
                'dept_code': 'SAFETY'
            },
            {
                'title': 'Electrical Safety Course',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 45000,
                'outline': 'Electrical Hazards | Lockout Tagout (LOTO) | Safe Tools Handling | Shock Prevention | Emergency Procedures',
                'description': 'Learn industrial electrical safety protocols, grounding, insulation, and LOTO steps.',
                'dept_code': 'SAFETY'
            },

            # Spoken English & IELTS (ENGLISH)
            {
                'title': 'Intermediate Spoken English',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 25500,
                'outline': 'Interactive Sessions | Newspaper Reading | Self Confidence | Conversation & Listening | Vocabulary | Parts of Speech | Tenses',
                'description': 'Build daily conversational confidence, vocabulary, and correct grammar usage.',
                'dept_code': 'ENGLISH'
            },
            {
                'title': 'Advance Spoken English',
                'duration': '3 Months',
                'registration_fee': 2000,
                'fee': 28500,
                'outline': 'Interactive Sessions | Debate & Presentation | Self Confidence Practice | Conversation & Public Speaking | Newspaper Reading',
                'description': 'Master fluent public speaking, pronunciation, business english, and debating.',
                'dept_code': 'ENGLISH'
            },
            {
                'title': 'Diploma in Spoken English',
                'duration': '6 Months',
                'registration_fee': 2000,
                'fee': 47500,
                'outline': 'Basic to Advance Spoken English, Pronunciation, Grammar, Writing Skills & Presentation',
                'description': 'Complete semester-based Spoken and Written English training program.',
                'dept_code': 'ENGLISH'
            },
            {
                'title': 'IELTS Preparation Course',
                'duration': '8 Weeks',
                'registration_fee': 2000,
                'fee': 38000,
                'outline': 'Reading: writing Opinions, inferences, implied meaning. Spoken: communication, coherent ideas. Writing: responses, grammar. Listening: factual ideas, purposes.',
                'description': 'Complete preparation for the Academic & General IELTS examination.',
                'dept_code': 'ENGLISH'
            },

            # Photography & Videography (PHOTO)
            {
                'title': 'iPhone & Mobile Photography',
                'duration': '1 Month',
                'registration_fee': 2000,
                'fee': 18000,
                'outline': 'Camera Basic & Composition | Focus, Exposure, HDR & Grid | Framing | Lighting & Angles | Natural & Artificial Lights | Contrast Lighting',
                'description': 'Capture professional pictures, adjust lighting, and apply composition rules using mobile phone cameras.',
                'dept_code': 'PHOTO'
            },
            {
                'title': 'DSLR Photography Course',
                'duration': '2 Months',
                'registration_fee': 2000,
                'fee': 38000,
                'outline': 'DSLR Setup | Exposure Triangle | Manual Mode | Depth of Field | Composition | Lighting | Adobe Lightroom & Photoshop | Product & Food Photography | Portfolio',
                'description': 'Master DSLR camera operation, studio lighting, product shoots, and Lightroom editing.',
                'dept_code': 'PHOTO'
            }
        ]

        # Seed courses
        for c in courses_data:
            dept_id = get_dept(c['dept_code'])
            if dept_id:
                new_c = Course(
                    title=c['title'],
                    duration=c['duration'],
                    registration_fee=c['registration_fee'],
                    fee=c['fee'],
                    outline=c['outline'],
                    description=c['description'],
                    department_id=dept_id,
                    created_by_id=admin_id
                )
                db.session.add(new_c)
                print(f"Added course: {c['title']} under {c['dept_code']}")

        db.session.commit()
        print("Database seeding complete!")

if __name__ == '__main__':
    seed()
