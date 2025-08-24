package com.example.futuristicapp

import android.content.Intent
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import androidx.appcompat.app.AppCompatActivity

class SplashActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_splash)

        // تحميل أكواد التفعيل عند التشغيل الأول
        val prefs = getSharedPreferences("app_initialized", MODE_PRIVATE)
        val isInitialized = prefs.getBoolean("is_initialized", false)
        
        if (!isInitialized) {
            CodeUtils.loadActivationCodesFromAsset(this)
            
            val editor = prefs.edit()
            editor.putBoolean("is_initialized", true)
            editor.apply()
        }

        Handler(Looper.getMainLooper()).postDelayed({
            val intent = Intent(this, LoginActivity::class.java)
            startActivity(intent)
            finish()
        }, 2000)
    }
}
