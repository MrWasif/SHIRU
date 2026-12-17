# SHIRU — Family Vault & Portal

**SHIRU** is a modern, privacy-focused family portal and vault web application built with **React**, **Vite**, and **Supabase**. It features an interactive ambient lamp theme switcher, a high-contrast glossy black and metallic ash interface, client-side AES-GCM encryption, and complete family member management.

---

### 🌐 Live Demo
👉 **[Test SHIRU Live](https://shiru-psi.vercel.app/)**

---

### 🧪 How to Test (Demo Note)
This project is currently in its **feature testing & demo phase**. Authentic phone number and email verification has not been integrated yet—that is planned for a future public release.

To explore the app:
- Use **any dummy email or phone number** and follow the on-screen instructions to sign up and log in.
- Pull or click the **interactive lamp cord** to test the dynamic ambient lighting and color themes.
- Explore the multi-step authentication flows, profile editing, and family management dashboard.

---

## ✨ Key Features

- **Interactive Ambient Lamp Theming**
  - Pull or click the lamp cord to cycle through ambient hue themes (`SHIRU_HUES`).
  - Automatic state and theme persistence via `localStorage`.
  - Sleek, responsive glossy piano black and metallic ash visual design with crisp white typography.

- **Security & Privacy First**
  - **Client-Side Encryption:** Protects sensitive user data using **Web Crypto API (AES-GCM)** encryption and client-side hashing before storing records in Supabase.
  - **Multi-Step Authentication:** Complete login, sign-up with OTP verification, and password reset workflows.
  - **Strict Validation:** Enforced input validation across authentication and registration forms.

- **Family & Member Management**
  - Dedicated family and member registration workflows (`app_users` and `family_members`).
  - Role-based admin approvals for incoming family members and member removal controls.
  - Smooth navigation with consistent Back and Sign Out controls, plus profile editing.

---

## 🛠️ Tech Stack

- **Frontend:** React, JavaScript (ES6+), HTML5, CSS3
- **Build Tool:** Vite
- **Backend / Database:** Supabase
- **Security:** Web Crypto API (AES-GCM encryption & hashing)
- **State Persistence:** React Context API & `localStorage`

---

## 🚀 Run Locally

1. **Clone the repository**
   ```bash
   git clone [https://github.com/MrWasif/Family-Vault.git](https://github.com/MrWasif/Family-Vault.git)
   cd Family-Vault
