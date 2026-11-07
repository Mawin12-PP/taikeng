#!/usr/bin/env python3
"""
Logo Trivia Master Data Builder (160+ Brands Edition)
Lead Data Engineer
160+ Iconic Brands (Global & Thai Household Brands with English names)
Strictly Wikimedia Commons .svg / .png + Official CI Hex Color Palettes
"""

import os
import json
import hashlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

MASTER_160 = [
    # --- 1-23: Global Tech, Internet & Social Media ---
    {"brand_name": "Apple", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/fa/Apple_logo_black.svg", "color_palette": "#000000, #A2AAAD"},
    {"brand_name": "Google", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/2f/Google_2015_logo.svg", "color_palette": "#4285F4, #EA4335, #FBBC05, #34A853"},
    {"brand_name": "Microsoft", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/9/96/Microsoft_logo_%282012%29.svg", "color_palette": "#F25022, #7FBA00, #00A4EF, #FFB900"},
    {"brand_name": "Meta", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/7/7b/Meta_Platforms_Inc._logo.svg", "color_palette": "#0081FB, #0064E0, #FFFFFF"},
    {"brand_name": "Instagram", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/e/e7/Instagram_logo_2016.svg", "color_palette": "#E4405F, #833AB4, #FCAF45"},
    {"brand_name": "YouTube", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/0/09/YouTube_full-color_icon_%282017%29.svg", "color_palette": "#FF0000, #282828, #FFFFFF"},
    {"brand_name": "Netflix", "category": "Entertainment", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/0/08/Netflix_2015_logo.svg", "color_palette": "#E50914, #000000"},
    {"brand_name": "Spotify", "category": "Entertainment", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/8/84/Spotify_icon.svg", "color_palette": "#1DB954, #191414"},
    {"brand_name": "Amazon", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/a9/Amazon_logo.svg", "color_palette": "#FF9900, #146EB4, #000000"},
    {"brand_name": "TikTok", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/a6/Tiktok_icon.svg", "color_palette": "#000000, #00F2FE, #FE2C55"},
    {"brand_name": "Twitter / X", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/6/6f/Logo_of_Twitter.svg", "color_palette": "#1DA1F2, #FFFFFF"},
    {"brand_name": "LINE", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/4/41/LINE_logo.svg", "color_palette": "#06C755, #FFFFFF"},
    {"brand_name": "Shopee", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/fe/Shopee.svg", "color_palette": "#EE4D2D, #FFFFFF"},
    {"brand_name": "Grab", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/f6/Grab_Logo.svg", "color_palette": "#00B14F, #FFFFFF"},
    {"brand_name": "Lazada", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/4/4d/Lazada_%282019%29.svg", "color_palette": "#0F146D, #F5115C, #FF6600"},
    {"brand_name": "Twitch", "category": "Entertainment", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/26/Twitch_logo.svg", "color_palette": "#9146FF, #000000, #FFFFFF"},
    {"brand_name": "Telegram", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/8/82/Telegram_logo.svg", "color_palette": "#2AABEE, #FFFFFF"},
    {"brand_name": "Pinterest", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/0/08/Pinterest-logo.png", "color_palette": "#E60023, #FFFFFF"},
    {"brand_name": "Reddit", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/b4/Reddit_logo.svg", "color_palette": "#FF4500, #FFFFFF"},
    {"brand_name": "LinkedIn", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/c/ca/LinkedIn_logo_initials.png", "color_palette": "#0A66C2, #FFFFFF"},
    {"brand_name": "WhatsApp", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/6/6b/WhatsApp.svg", "color_palette": "#25D366, #FFFFFF"},
    {"brand_name": "Uber", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/c/cc/Uber_logo_2018.png", "color_palette": "#000000, #FFFFFF"},
    {"brand_name": "Airbnb", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/6/69/Airbnb_Logo_B%C3%A9lo.svg", "color_palette": "#FF5A5F, #00A699, #FC642D"},

    # --- 24-41: Electronics, Hardware, PCs & Gaming ---
    {"brand_name": "Samsung", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/a7/Samsung_logo.svg", "color_palette": "#1428A0, #FFFFFF"},
    {"brand_name": "Sony", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/c/ca/Sony_logo.svg", "color_palette": "#000000, #FFFFFF"},
    {"brand_name": "Nintendo", "category": "Entertainment", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/b3/Nintendo_red_logo.svg", "color_palette": "#E60012, #FFFFFF"},
    {"brand_name": "PlayStation", "category": "Entertainment", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/0/00/PlayStation_logo.svg", "color_palette": "#003791, #0070D1"},
    {"brand_name": "Xbox", "category": "Entertainment", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/f9/Xbox_one_logo.svg", "color_palette": "#107C10, #0E7A0D, #FFFFFF"},
    {"brand_name": "Xiaomi", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/29/Xiaomi_logo.svg", "color_palette": "#FF6900, #FFFFFF"},
    {"brand_name": "Canon", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/8/8d/Canon_logo.svg", "color_palette": "#CC0000, #000000"},
    {"brand_name": "Intel", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/8/85/Intel_logo_2023.svg", "color_palette": "#0068B5, #00C7FD"},
    {"brand_name": "AMD", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/7/7c/AMD_Logo.svg", "color_palette": "#ED1C24, #000000"},
    {"brand_name": "Nvidia", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/21/Nvidia_logo.svg", "color_palette": "#76B900, #000000"},
    {"brand_name": "LG", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/8/8d/LG_logo_%282014%29.svg", "color_palette": "#A50034, #6B6868"},
    {"brand_name": "Panasonic", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/9/95/Panasonic_logo.svg", "color_palette": "#004098, #FFFFFF"},
    {"brand_name": "Dell", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/1/18/Dell_logo_2016.svg", "color_palette": "#007DB8, #444444"},
    {"brand_name": "HP", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/ad/HP_logo_2012.svg", "color_palette": "#0096D6, #000000"},
    {"brand_name": "Lenovo", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/b8/Lenovo_logo_2015.svg", "color_palette": "#E2231A, #000000"},
    {"brand_name": "Asus", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/d/de/Asus-Logo.svg", "color_palette": "#00539B, #000000"},
    {"brand_name": "Acer", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/0/00/Acer_2011.svg", "color_palette": "#83B81A, #000000"},
    {"brand_name": "Vivo", "category": "Tech", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/e/e5/Vivo_logo_2019.svg", "color_palette": "#415FFF, #FFFFFF"},

    # --- 42-59: Global Fast Food & Dining ---
    {"brand_name": "McDonald's", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/3/36/McDonald%27s_Golden_Arches.svg", "color_palette": "#FFC72C, #DA291C"},
    {"brand_name": "KFC", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/bf/KFC_logo.svg", "color_palette": "#A3080C, #FFFFFF, #000000"},
    {"brand_name": "Starbucks", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/f6/Starbucks-wordmark-green.svg", "color_palette": "#00704A, #FFFFFF"},
    {"brand_name": "Burger King", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/c/cc/Burger_King_2020.svg", "color_palette": "#D62300, #FF8732, #502314"},
    {"brand_name": "Subway", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/5/5c/Subway_2016_logo.svg", "color_palette": "#008C15, #FFC20E"},
    {"brand_name": "Pizza Hut", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/2a/Pizza_Hut_logo_2010_North_America.svg", "color_palette": "#EE3124, #000000, #00A859"},
    {"brand_name": "Domino's Pizza", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/7/74/Dominos_pizza_logo.svg", "color_palette": "#006491, #E31837"},
    {"brand_name": "Dairy Queen", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/ae/Dairy_Queen_logo.svg", "color_palette": "#00629B, #EE3824, #FFFFFF"},
    {"brand_name": "Krispy Kreme", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/e/ec/Krispy_Kreme_logo.svg", "color_palette": "#006838, #ED1C24, #FFFFFF"},
    {"brand_name": "Baskin-Robbins", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/d/d8/Baskin-Robbins_logo.svg", "color_palette": "#FF1C83, #005FA8"},
    {"brand_name": "Coca-Cola", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/c/ce/Coca-Cola_logo.svg", "color_palette": "#F40009, #FFFFFF"},
    {"brand_name": "Pepsi", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/0/0f/Pepsi_logo_2014.svg", "color_palette": "#004B93, #E32934, #FFFFFF"},
    {"brand_name": "Heineken", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/24/Heineken_logo.svg", "color_palette": "#008200, #FF0000, #000000"},
    {"brand_name": "Red Bull", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/9/91/Logo_of_Red_bull.svg", "color_palette": "#CC0033, #002244, #FFCC00"},
    {"brand_name": "Asahi", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/b2/Asahi_logo.svg", "color_palette": "#000000, #C8102E, #A2AAAD"},
    {"brand_name": "Lipton", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/0/0e/Lipton_logo.png", "color_palette": "#ED1C24, #FFCC00, #005A9C"},
    {"brand_name": "Nescafé", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/23/Nescaf%C3%A9_logo_2014.svg", "color_palette": "#ED1C24, #000000"},
    {"brand_name": "KitKat", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/ab/Logo_of_the_KitKat.svg", "color_palette": "#D12026, #FFFFFF"},

    # --- 60-69: Food, Snacks & Confectionery ---
    {"brand_name": "Oreo", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/bc/Oreo_O%27s_logo.png", "color_palette": "#002B49, #FFFFFF"},
    {"brand_name": "Lay's", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/c/c4/Lay%27s_2025.svg", "color_palette": "#ED1C24, #FFD200, #FFFFFF"},
    {"brand_name": "Nestlé", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/bf/Nestl%C3%A9_textlogo.svg", "color_palette": "#005CA9, #5C768D"},
    {"brand_name": "Pringles", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/3/33/Pringles_logo.png", "color_palette": "#E51B24, #000000, #FFD200"},
    {"brand_name": "Nutella", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/f1/Nutella_logo.svg", "color_palette": "#000000, #E0232A"},
    {"brand_name": "Toblerone", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/7/70/Toblerone_logo22.svg", "color_palette": "#9D1E2D, #FFD200"},
    {"brand_name": "Magnum", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/e/ec/Magnum_logo.svg", "color_palette": "#582C12, #D4AF37"},
    {"brand_name": "Chupa Chups", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/8/8c/Chupa_Chups_logo.svg", "color_palette": "#FFCC00, #ED1C24"},
    {"brand_name": "M&M's", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/e/e5/M%26M%27s_logo.svg", "color_palette": "#5C2A1E, #FFFFFF"},
    {"brand_name": "Snickers", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/9/97/Snickers_logo.svg", "color_palette": "#003882, #ED1C24, #FFFFFF"},

    # --- 70-89: Fashion, Sportswear & Luxury ---
    {"brand_name": "Nike", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/a6/Logo_NIKE.svg", "color_palette": "#000000, #FFFFFF"},
    {"brand_name": "Adidas", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/20/Adidas_Logo.svg", "color_palette": "#000000, #FFFFFF"},
    {"brand_name": "Puma", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/ae/Puma-logo-%28text%29.svg", "color_palette": "#000000, #00A651"},
    {"brand_name": "Under Armour", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/4/44/Under_armour_logo.svg", "color_palette": "#000000, #1D1D1D"},
    {"brand_name": "New Balance", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/e/ea/New_Balance_logo.svg", "color_palette": "#CF102D, #000000"},
    {"brand_name": "Converse", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/3/30/Converse_logo.svg", "color_palette": "#000000, #FFFFFF"},
    {"brand_name": "Uniqlo", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/3/37/UNIQLO_logo_%28Japanese%29.svg", "color_palette": "#EE1C25, #FFFFFF"},
    {"brand_name": "Zara", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/fd/Zara_Logo.svg", "color_palette": "#000000, #FFFFFF"},
    {"brand_name": "H&M", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/5/53/H%26M-Logo.svg", "color_palette": "#CD040B, #FFFFFF"},
    {"brand_name": "IKEA", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/c/c5/Ikea_logo.svg", "color_palette": "#0058A3, #FFDB00"},
    {"brand_name": "Levi's", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/7/75/Levi%27s_logo.svg", "color_palette": "#C41230, #FFFFFF"},
    {"brand_name": "Calvin Klein", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/e/e2/Calvin_Klein_logo.svg", "color_palette": "#000000, #FFFFFF"},
    {"brand_name": "Tommy Hilfiger", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/26/Tommy_Hilfiger_logo.svg", "color_palette": "#00174F, #CC0C2F, #FFFFFF"},
    {"brand_name": "Ray-Ban", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/8/87/Ray-Ban_logo.svg", "color_palette": "#E41B23, #FFFFFF"},
    {"brand_name": "Gucci", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/2e/Gucci_Logo.svg", "color_palette": "#000000, #006644, #CC0000"},
    {"brand_name": "Louis Vuitton", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/6/6a/Louis_Vuitton_logo.svg", "color_palette": "#000000, #4C3C30"},
    {"brand_name": "Chanel", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/9/92/Chanel_logo_interlocking_cs.svg", "color_palette": "#000000, #FFFFFF"},
    {"brand_name": "Prada", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/b8/Prada-Logo.svg", "color_palette": "#000000, #FFFFFF"},
    {"brand_name": "Rolex", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/1/1c/Rolex_wordmark_logo.svg", "color_palette": "#006039, #A37E2C"},
    {"brand_name": "Omega", "category": "Fashion", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/fb/Omega_Logo.svg", "color_palette": "#C40D2E, #000000"},

    # --- 90-108: Automotive & Transport Manufacturers ---
    {"brand_name": "Toyota", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/9/9d/Toyota_carlogo.svg", "color_palette": "#EB0A1E, #000000, #FFFFFF"},
    {"brand_name": "Honda", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/0/09/Honda-logo.svg", "color_palette": "#E40521, #000000"},
    {"brand_name": "Isuzu", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/24/Isuzu_wordmark.svg", "color_palette": "#ED1B24, #000000"},
    {"brand_name": "Mazda", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/b6/Mazda_logo_with_emblem%2C_new.svg", "color_palette": "#101010, #737373"},
    {"brand_name": "Mitsubishi", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/5/5a/Mitsubishi_logo.svg", "color_palette": "#ED1C24, #000000"},
    {"brand_name": "Nissan", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/23/Nissan_2020_logo.svg", "color_palette": "#C3002F, #000000"},
    {"brand_name": "Ford", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/a0/Ford_Motor_Company_Logo.svg", "color_palette": "#003478, #FFFFFF"},
    {"brand_name": "BMW", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/4/44/BMW.svg", "color_palette": "#0066B1, #000000, #FFFFFF"},
    {"brand_name": "Mercedes-Benz", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/9/90/Mercedes-Logo.svg", "color_palette": "#000000, #333333"},
    {"brand_name": "Audi", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/9/92/Audi-Logo_2016.svg", "color_palette": "#000000, #BB0A30"},
    {"brand_name": "Volkswagen", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/6/6d/Volkswagen_logo_2019.svg", "color_palette": "#001E50, #FFFFFF"},
    {"brand_name": "Volvo", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/29/Volvo-Iron-Mark-Black.svg", "color_palette": "#003057, #1E1E1E"},
    {"brand_name": "Hyundai", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/4/44/Hyundai_Motor_Company_logo.svg", "color_palette": "#002C6C, #00AAD2"},
    {"brand_name": "BYD", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/3/30/BYD_Auto_2022_logo.svg", "color_palette": "#C8102E, #000000"},
    {"brand_name": "Tesla", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/bd/Tesla_Motors.svg", "color_palette": "#E82127, #000000"},
    {"brand_name": "Lamborghini", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/d/df/Lamborghini_Logo.svg", "color_palette": "#DDB321, #000000"},
    {"brand_name": "Yamaha", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/8/8b/Yamaha_Motor_Logo_%28full%29.svg", "color_palette": "#E60012, #000000"},
    {"brand_name": "Harley-Davidson", "category": "Automotive", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/d/de/Harley-Davidson_logo.svg", "color_palette": "#FF6600, #000000, #FFFFFF"},
    {"brand_name": "Boeing", "category": "Aerospace", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/4/4f/Boeing_full_logo.svg", "color_palette": "#0033A0, #000000"},

    # --- 109-115: Toys, Entertainment & Personal Care ---
    {"brand_name": "LEGO", "category": "Toys", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/24/LEGO_logo.svg", "color_palette": "#D11013, #FFD000, #000000, #FFFFFF"},
    {"brand_name": "Barbie", "category": "Toys", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/0/0b/Barbie_Logo.svg", "color_palette": "#E00075, #FFFFFF"},
    {"brand_name": "Disney", "category": "Entertainment", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/3/3e/Disney_wordmark.svg", "color_palette": "#113CCF, #FFFFFF"},
    {"brand_name": "DC Comics", "category": "Entertainment", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/3/3d/DC_Comics_logo.svg", "color_palette": "#0078F0, #000000, #FFFFFF"},
    {"brand_name": "Sephora", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/1/1a/Sephora_logo.svg", "color_palette": "#000000, #FFFFFF"},
    {"brand_name": "Colgate", "category": "FMCG", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/9/90/Colgate_logo.svg", "color_palette": "#E11A27, #FFFFFF"},
    {"brand_name": "Gillette", "category": "FMCG", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/1/16/Gillette_logo.svg", "color_palette": "#00205B, #FFFFFF"},

    # --- 116-125: Global Finance, Payments & Logistics ---
    {"brand_name": "Visa", "category": "Finance", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/5/5e/Visa_Inc._logo.svg", "color_palette": "#1A1F71, #F7B600"},
    {"brand_name": "Mastercard", "category": "Finance", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/2a/Mastercard-logo.svg", "color_palette": "#EB001B, #F79E1B"},
    {"brand_name": "American Express", "category": "Finance", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/fa/American_Express_logo_%282018%29.svg", "color_palette": "#006FCF, #FFFFFF"},
    {"brand_name": "PayPal", "category": "Finance", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/b5/PayPal.svg", "color_palette": "#003087, #0079C1, #00457C"},
    {"brand_name": "eBay", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/1/1b/EBay_logo.svg", "color_palette": "#E53238, #0064D2, #F5AF02, #86B817"},
    {"brand_name": "DHL", "category": "Logistics", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/ac/DHL_Logo.svg", "color_palette": "#D40511, #FFCC00"},
    {"brand_name": "FedEx", "category": "Logistics", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/9/9d/FedEx_Express.svg", "color_palette": "#4D148C, #FF6600"},
    {"brand_name": "Emirates", "category": "Airlines", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/d/d0/Emirates_logo.svg", "color_palette": "#D71921, #D4AF37, #FFFFFF"},
    {"brand_name": "Qatar Airways", "category": "Airlines", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/8/85/Qatar_Airways_logo.svg", "color_palette": "#5C0632, #8A8D8F"},
    {"brand_name": "Singapore Airlines", "category": "Airlines", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/6/6b/Singapore_Airlines_Logo_2.svg", "color_palette": "#00205B, #F8B32B"},

    # --- 126-163: Thai Household Brands (Using Everyday Recognized English Names) ---
    {"brand_name": "KBank", "category": "Bank", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/9/97/Kasikornbank_Logo.svg", "color_palette": "#00A950, #1E1E1E"},
    {"brand_name": "SCB", "category": "Bank", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/f5/Siam_Commercial_Bank_Logo.svg", "color_palette": "#4E2E7F, #FDB913"},
    {"brand_name": "Bangkok Bank", "category": "Bank", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/1/14/Bangkok_Bank_2023_%28Thai_version%29.svg", "color_palette": "#1E3A8A, #F59E0B, #DC2626"},
    {"brand_name": "Krungsri", "category": "Bank", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/f0/Krungsri_Logo.svg", "color_palette": "#FFD100, #4A4A49"},
    {"brand_name": "BAAC", "category": "Bank", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/1/17/BAAC_Logo.svg", "color_palette": "#006633, #FFD100"},
    {"brand_name": "PTT", "category": "Energy", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/a8/PTT_Public_Company_logo.svg", "color_palette": "#004C97, #E30613"},
    {"brand_name": "Bangchak", "category": "Energy", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/2/2c/Bangchak_Corporation_logo.svg", "color_palette": "#0079C1, #78BE20"},
    {"brand_name": "SCG", "category": "Conglomerate", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/b7/SCG_Logo_Transparent.png", "color_palette": "#ED1C24, #58595B"},
    {"brand_name": "CP", "category": "Conglomerate", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/6/6f/CP_Group_Logo.svg", "color_palette": "#ED1C24, #005A9C, #FFD200"},
    {"brand_name": "CP ALL", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/fb/CP_ALL_Logo.svg", "color_palette": "#ED1C24, #005A9C"},
    {"brand_name": "CPF", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/8/8d/CPF_Logo.svg", "color_palette": "#ED1C24, #005A9C"},
    {"brand_name": "7-Eleven", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/e/e0/7-Eleven_logo_2021.svg", "color_palette": "#008060, #EE3124, #F58220"},
    {"brand_name": "Lotus's", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/c/c6/Lotus%27s_Logo.svg", "color_palette": "#00A499, #FDB813"},
    {"brand_name": "Big C", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/a5/Big_C_Logo.svg", "color_palette": "#ED1C24, #95C11F"},
    {"brand_name": "Central", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/6/69/Central_Group_Logo.svg", "color_palette": "#C8102E, #1A1A1A"},
    {"brand_name": "Makro", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/7/71/Makro_logo.svg", "color_palette": "#ED1C24, #005A9C"},
    {"brand_name": "HomePro", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/f7/HomePro_Logo.svg", "color_palette": "#005AAB, #F39200"},
    {"brand_name": "Tops", "category": "Retail", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/0/0f/Tops_Logo.svg", "color_palette": "#ED1C24, #FFD100"},
    {"brand_name": "Singha", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/0/08/Singha_Beer_Logo.png", "color_palette": "#DA291C, #FFC72C"},
    {"brand_name": "Thai Life Insurance", "category": "Insurance", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/3/3c/Thai_Life_Insurance_Logo.svg", "color_palette": "#0055A5, #ED1C24"},
    {"brand_name": "AIS", "category": "Telecommunications", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/3/3b/Advanced_Info_Service_logo.svg", "color_palette": "#78BE20, #000000"},
    {"brand_name": "True", "category": "Telecommunications", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/1/1c/True_Corporation_%28Thailand%29.svg", "color_palette": "#ED1C24, #F58220"},
    {"brand_name": "Dtac", "category": "Telecommunications", "logo_url": "https://upload.wikimedia.org/wikipedia/th/1/13/DTAC_Logo.svg", "color_palette": "#00A9E0, #FFFFFF"},
    {"brand_name": "BTS", "category": "Transport", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/3/33/BTS-Logo_Dark_Green.svg", "color_palette": "#008000, #0000FF"},
    {"brand_name": "MRT", "category": "Transport", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/a/ae/MRT_%28Bangkok%29_logo_with_name.svg", "color_palette": "#002D62, #009EE0"},
    {"brand_name": "Thailand Post", "category": "Logistics", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/fc/ThailandPost_Logo_%282021%29.svg", "color_palette": "#ED1C24, #003366"},
    {"brand_name": "Flash Express", "category": "Logistics", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/b5/Flash_Express_Logo.svg", "color_palette": "#FFD200, #1A1A1A"},
    {"brand_name": "Kerry Express", "category": "Logistics", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/0/07/Kerrry_Express.svg", "color_palette": "#F58220, #1A1A1A"},
    {"brand_name": "Thai Airways", "category": "Airlines", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/3/3e/Thai_Airways_logo.svg", "color_palette": "#4B1E78, #E39400, #E4007C"},
    {"brand_name": "Bangkok Airways", "category": "Airlines", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/d/d5/Bangkok_Airways_Logo.svg", "color_palette": "#003876, #009FE3"},
    {"brand_name": "Nok Air", "category": "Airlines", "logo_url": "https://upload.wikimedia.org/wikipedia/th/0/06/Nok_Air_Logo.svg", "color_palette": "#FFDD00, #333333"},
    {"brand_name": "AirAsia", "category": "Airlines", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/f/f5/AirAsia_New_Logo.svg", "color_palette": "#ED1C24, #FFFFFF"},
    {"brand_name": "Mama", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/c/c7/Thai_President_Foods_Logo.svg", "color_palette": "#EE2E24, #FFCC00, #000000"},
    {"brand_name": "MK Restaurant", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/b/bb/MK_Restaurant_Logo.svg", "color_palette": "#EE1C25, #FFDD00"},
    {"brand_name": "Major Cineplex", "category": "Entertainment", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/6/6a/Major_Cineplex_Logo.svg", "color_palette": "#B38808, #1A1A1A"},
    {"brand_name": "GMM Grammy", "category": "Entertainment", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/8/8a/GMM_Grammy_Logo.svg", "color_palette": "#E30613, #000000"},
    {"brand_name": "Workpoint", "category": "Entertainment", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/8/81/WORKPOINT_Logo.svg", "color_palette": "#ED1C24, #009944, #005BAC"},
    {"brand_name": "Ichitan", "category": "F&B", "logo_url": "https://upload.wikimedia.org/wikipedia/commons/5/5e/Ichitan_Logo.svg", "color_palette": "#009540, #E60012"}
]

def is_color_monochrome(hex_code: str) -> bool:
    """
    Checks if a single hex color code belongs to the achromatic group (black, white, or gray).
    A color is considered achromatic if:
    - Delta between max and min RGB channels is small (<= 15), OR
    - Saturation in HSV space is less than 10% (0.10).
    """
    hex_code = hex_code.strip().lstrip("#")
    r = int(hex_code[0:2], 16)
    g = int(hex_code[2:4], 16)
    b = int(hex_code[4:6], 16)
    diff = max(r, g, b) - min(r, g, b)
    max_c = max(r, g, b)
    s = (diff / max_c) if max_c > 0 else 0.0
    return diff <= 15 or s < 0.10

def is_palette_playable(palette_str: str) -> bool:
    """
    Determines if a color palette has recognizable chromatic CI colors.
    Returns True if at least one color is distinct/chromatic (e.g. Red, Yellow, Green, Blue, etc.).
    Returns False if ALL colors in the palette are monochrome (black, white, or gray).
    """
    colors = [c.strip() for c in str(palette_str).split(",") if c.strip()]
    if not colors:
        return False
    return not all(is_color_monochrome(c) for c in colors)


def get_brand_zoom(brand: str, category: str) -> dict:
    """
    Generates focal coordinates and magnification for Logo Snippet mode.
    Iconic brands have curated focal points targeting recognizable curves/features.
    All other brands use a deterministic bounding crop.
    """
    HANDCRAFTED = {
        "Apple": (3.0, 75, 42),
        "Google": (2.8, 30, 50),
        "Microsoft": (2.5, 45, 45),
        "Meta": (2.8, 50, 50),
        "Instagram": (2.8, 75, 30),
        "YouTube": (3.0, 48, 50),
        "Netflix": (3.0, 35, 50),
        "Spotify": (2.8, 48, 52),
        "Amazon": (3.0, 65, 70),
        "TikTok": (3.0, 55, 45),
        "Twitter / X": (3.0, 65, 35),
        "LINE": (2.8, 50, 50),
        "Shopee": (2.8, 50, 45),
        "Grab": (2.8, 45, 50),
        "Lazada": (2.8, 50, 45),
        "Twitch": (2.8, 55, 45),
        "Telegram": (3.0, 52, 48),
        "Pinterest": (3.0, 50, 45),
        "Reddit": (3.0, 65, 30),
        "LinkedIn": (2.8, 50, 50),
        "WhatsApp": (3.0, 45, 45),
        "Uber": (2.5, 50, 50),
        "Airbnb": (3.0, 50, 40),
        "Nike": (2.8, 30, 55),
        "Adidas": (2.8, 45, 40),
        "Puma": (3.0, 45, 45),
        "Starbucks": (2.8, 50, 30),
        "McDonald's": (3.0, 50, 35),
        "KFC": (2.8, 50, 40),
        "Burger King": (2.8, 55, 35),
        "Pepsi": (2.8, 50, 50),
        "Coca-Cola": (2.8, 45, 50),
        "Red Bull": (2.8, 45, 48),
        "Chanel": (3.0, 50, 50),
        "Gucci": (3.0, 50, 50),
        "Louis Vuitton": (3.0, 45, 55),
        "Toyota": (2.8, 50, 45),
        "Honda": (2.8, 50, 45),
        "BMW": (2.8, 40, 40),
        "Mercedes-Benz": (3.0, 50, 30),
        "Audi": (3.0, 42, 50),
        "Porsche": (2.8, 50, 45),
        "Lamborghini": (2.8, 50, 45),
        "Tesla": (2.8, 50, 40),
        "LEGO": (2.8, 40, 50),
        "Disney": (3.0, 30, 45),
        "7-Eleven": (2.8, 50, 45),
        "KBank": (2.8, 45, 45),
        "SCB": (2.8, 50, 45),
        "PTT": (2.8, 50, 45),
        "Thai Airways": (2.8, 55, 45),
    }
    if brand in HANDCRAFTED:
        z, x, y = HANDCRAFTED[brand]
        return {"zoom_level": z, "focus_x": x, "focus_y": y}
    h = int(hashlib.md5(brand.encode()).hexdigest(), 16)
    z = round(2.4 + (h % 9) * 0.1, 1)
    x = 35 + (h % 31)
    y = 35 + ((h // 100) % 31)
    return {"zoom_level": z, "focus_x": x, "focus_y": y}


def main():
    print(f"=== Validating & Exporting {len(MASTER_160)} Brands ===")
    assert len(MASTER_160) >= 150, f"Expected 150+ brands, got {len(MASTER_160)}"

    records = []
    for idx, item in enumerate(MASTER_160, 1):
        url = item["logo_url"]
        assert url.startswith("https://upload.wikimedia.org/"), f"Invalid Wikimedia URL for {item['brand_name']}"
        ext = url.split(".")[-1].lower()
        assert ext in ["svg", "png"], f"Invalid extension '{ext}' for {item['brand_name']}"
        
        is_playable = is_palette_playable(item["color_palette"])
        zoom_conf = get_brand_zoom(item["brand_name"], item["category"])
        record = {
            "id": f"LOGO_{idx:03d}",
            "brand_name": item["brand_name"],
            "category": item["category"],
            "logo_url": url,
            "color_palette": item["color_palette"],
            "is_color_playable": is_playable,
            "zoom_config": zoom_conf
        }
        records.append(record)

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    # 1. Export JSON
    json_path = os.path.join(data_dir, "Logo_MasterData.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    print(f"Saved JSON: {json_path} ({len(records)} brands)")

    # 2. Export Excel (Logo_MasterData.xlsx)
    wb = Workbook()
    ws = wb.active
    ws.title = "Logo_Trivia"
    ws.views.sheetView[0].showGridLines = True

    headers = ["id", "brand_name", "category", "logo_url", "color_palette", "is_color_playable", "zoom_config"]

    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    center_align = Alignment(horizontal="center", vertical="center")
    left_align = Alignment(horizontal="left", vertical="center")
    thin_border = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9"),
    )

    ws.append(headers)
    ws.row_dimensions[1].height = 28

    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center_align
        cell.border = thin_border

    zebra_fill = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
    white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    regular_font = Font(name="Segoe UI", size=10, color="1F2937")
    id_font = Font(name="Segoe UI", size=10, bold=True, color="1F4E79")
    url_font = Font(name="Segoe UI", size=9, color="2563EB", underline="single")

    for row_idx, rec in enumerate(records, 2):
        row_data = [
            rec["id"],
            rec["brand_name"],
            rec["category"],
            rec["logo_url"],
            rec["color_palette"],
            rec["is_color_playable"],
            json.dumps(rec["zoom_config"], ensure_ascii=False) if isinstance(rec["zoom_config"], dict) else (rec["zoom_config"] or "")
        ]
        ws.append(row_data)
        ws.row_dimensions[row_idx].height = 22
        fill = zebra_fill if row_idx % 2 == 0 else white_fill

        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.fill = fill
            cell.border = thin_border
            if col_idx == 1:
                cell.font = id_font
                cell.alignment = center_align
            elif col_idx == 4:
                cell.font = url_font
                cell.alignment = left_align
            elif col_idx in [2, 5]:
                cell.font = regular_font
                cell.alignment = left_align
            else:
                cell.font = regular_font
                cell.alignment = center_align

    ws.column_dimensions["A"].width = 14
    ws.column_dimensions["B"].width = 24
    ws.column_dimensions["C"].width = 22
    ws.column_dimensions["D"].width = 65
    ws.column_dimensions["E"].width = 32
    ws.column_dimensions["F"].width = 18
    ws.column_dimensions["G"].width = 16

    excel_path = os.path.join(data_dir, "Logo_MasterData.xlsx")
    wb.save(excel_path)
    print(f"Saved Excel: {excel_path}")
    print(f"SUCCESS: {len(records)} brands verified and exported perfectly!")

if __name__ == "__main__":
    main()
