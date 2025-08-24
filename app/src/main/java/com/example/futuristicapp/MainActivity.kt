package com.example.futuristicapp

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.appcompat.app.AppCompatActivity
import com.google.android.material.button.MaterialButton
import android.widget.Toast

class MainActivity : AppCompatActivity() {

    private lateinit var webView: WebView
    private lateinit var facebookLoginBtn: MaterialButton

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        // التحقق من صلاحية الاشتراك
        if (!CodeUtils.isSubscriptionValid(this)) {
            Toast.makeText(this, "انتهت صلاحية الاشتراك", Toast.LENGTH_SHORT).show()
            finish()
            return
        }

        webView = findViewById(R.id.webView)
        facebookLoginBtn = findViewById(R.id.facebookLoginBtn)

        setupWebView()
        setupFacebookLoginButton()
    }

    private fun setupWebView() {
        webView.settings.javaScriptEnabled = true
        webView.settings.domStorageEnabled = true
        webView.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                val url = request?.url?.toString() ?: return false
                
                // السماح فقط بالنطاقات المسموح بها
                if (url.startsWith("https://v2.fewfeed.com/") || 
                    url.startsWith("https://www.facebook.com/")) {
                    
                    // إذا تم تسجيل الدخول بنجاح في فيسبوك، إعادة التوجيه إلى Fewfeed
                    if (url.contains("https://www.facebook.com/?sk=welcome") || 
                        url.contains("https://www.facebook.com/home.php")) {
                        webView.loadUrl("https://v2.fewfeed.com/tool/auto-post-fb-group")
                        return true
                    }
                    
                    return false
                }
                
                // إذا كان الرابط خارج النطاقات المسموح بها، فتحه في المتصفح الخارجي
                val intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
                startActivity(intent)
                return true
            }
        }
        
        // تحميل Fewfeed كواجهة افتراضية
        webView.loadUrl("https://v2.fewfeed.com/tool/auto-post-fb-group")
    }

    private fun setupFacebookLoginButton() {
        facebookLoginBtn.setOnClickListener {
            // فتح صفحة تسجيل الدخول في فيسبوك
            webView.loadUrl("https://www.facebook.com/")
        }
    }

    override fun onBackPressed() {
        // السماح بالتنقل للخلف داخل النطاقات المسموح بها فقط
        if (webView.canGoBack()) {
            val currentUrl = webView.url ?: ""
            if (currentUrl.startsWith("https://v2.fewfeed.com/") || 
                currentUrl.startsWith("https://www.facebook.com/")) {
                webView.goBack()
            } else {
                webView.loadUrl("https://v2.fewfeed.com/tool/auto-post-fb-group")
            }
        } else {
            super.onBackPressed()
        }
    }
}
