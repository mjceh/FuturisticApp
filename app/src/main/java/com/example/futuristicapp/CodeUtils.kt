package com.example.futuristicapp

import android.content.Context
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKeys
import java.io.BufferedReader
import java.io.InputStreamReader

object CodeUtils {
    
    private const val SHARED_PREFS_NAME = "encrypted_subscription"
    private const val CODE_KEY = "activation_code"
    private const val EXPIRY_KEY = "expiry_date"
    private const val USED_CODES_KEY = "used_codes"
    
    private fun getMasterKey(context: Context): String {
        return MasterKeys.getOrCreate(
            MasterKeys.AES256_GCM_SPEC
        )
    }
    
    fun getEncryptedPrefs(context: Context): EncryptedSharedPreferences {
        val masterKeyAlias = getMasterKey(context)
        
        return EncryptedSharedPreferences.create(
            SHARED_PREFS_NAME,
            masterKeyAlias,
            context,
            EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
            EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM
        ) as EncryptedSharedPreferences
    }
    
    fun isValidCodeFormat(code: String): Boolean {
        val pattern = "[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}".toRegex()
        return pattern.matches(code)
    }
    
    fun loadActivationCodesFromAsset(context: Context) {
        val prefs = getEncryptedPrefs(context)
        val editor = prefs.edit()
        
        try {
            val inputStream = context.assets.open("activation_codes.csv")
            val bufferedReader = BufferedReader(InputStreamReader(inputStream))
            val codes = mutableListOf<String>()
            
            // تخطي السطر الأول (الرأس)
            bufferedReader.readLine()
            
            var line: String? = bufferedReader.readLine()
            while (line != null) {
                val code = line.split(",")[0]
                codes.add(code)
                line = bufferedReader.readLine()
            }
            
            // حفظ الأكواد في SharedPreferences المشفرة
            val codesString = codes.joinToString(",")
            editor.putString("valid_codes", codesString)
            editor.apply()
            
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }
    
    fun isValidActivationCode(context: Context, code: String): Boolean {
        val prefs = getEncryptedPrefs(context)
        
        // التحقق من التنسيق
        if (!isValidCodeFormat(code)) {
            return false
        }
        
        // التحقق من الأكواد المستخدمة
        val usedCodes = prefs.getString(USED_CODES_KEY, "")?.split(",") ?: emptyList()
        if (usedCodes.contains(code)) {
            return false
        }
        
        // التحقق من الكود في القائمة المخزنة
        val validCodes = prefs.getString("valid_codes", "")?.split(",") ?: emptyList()
        return validCodes.contains(code)
    }
    
    fun activateCode(context: Context, code: String) {
        val prefs = getEncryptedPrefs(context)
        val editor = prefs.edit()
        
        // تخزين الكود المستخدم
        val usedCodes = (prefs.getString(USED_CODES_KEY, "")?.split(",")?.toMutableList() ?: mutableListOf()).apply {
            add(code)
        }.joinToString(",")
        editor.putString(USED_CODES_KEY, usedCodes)
        
        // تحديد تاريخ انتهاء الصلاحية (30 يومًا)
        val expiry = System.currentTimeMillis() + (30 * 24 * 60 * 60 * 1000)
        editor.putLong(EXPIRY_KEY, expiry)
        editor.putBoolean(CODE_KEY, true)
        
        editor.apply()
    }
    
    fun isSubscriptionValid(context: Context): Boolean {
        val prefs = getEncryptedPrefs(context)
        val active = prefs.getBoolean(CODE_KEY, false)
        val expiry = prefs.getLong(EXPIRY_KEY, 0)
        return active && System.currentTimeMillis() < expiry
    }
}
