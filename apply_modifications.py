import os
import re
from pathlib import Path

def print_header(title):
    print("\n" + "="*50)
    print(f" {title}")
    print("="*50)

def backup_file(file_path):
    """إنشاء نسخة احتياطية من الملف قبل التعديل"""
    if os.path.exists(file_path):
        backup_path = file_path + ".backup"
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            with open(backup_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f" ✓ تم إنشاء نسخة احتياطية: {backup_path}")
            return True
        except Exception as e:
            print(f" ✗ فشل إنشاء النسخة الاحتياطية: {str(e)}")
            return False
    return False

def replace_file_content(file_path, new_content):
    """استبدال محتوى الملف بالكامل"""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f" ✓ تم تحديث الملف: {file_path}")
        return True
    except Exception as e:
        print(f" ✗ فشل تحديث الملف {file_path}: {str(e)}")
        return False

def fix_code_utils():
    """إصلاح ملف CodeUtils.kt"""
    print_header("1. إصلاح ملف CodeUtils.kt")
    
    package_name = "com.example.futuristicapp"
    code_utils_path = f"app/src/main/java/{package_name.replace('.', '/')}/CodeUtils.kt"
    
    # التأكد من وجود الملف
    if not os.path.exists(code_utils_path):
        print(f" ✗ ملف غير موجود: {code_utils_path}")
        print("   جارٍ إنشاء الملف...")
        os.makedirs(os.path.dirname(code_utils_path), exist_ok=True)
    
    # محتوى الملف المُصلح
    code_utils_content = f'''package {package_name}

import android.content.Context
import android.util.Log
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKeys
import java.io.BufferedReader
import java.io.InputStreamReader

object CodeUtils {{
    
    private const val TAG = "CodeUtils"
    private const val SHARED_PREFS_NAME = "encrypted_subscription"
    private const val CODE_KEY = "activation_code"
    private const val EXPIRY_KEY = "expiry_date"
    private const val USED_CODES_KEY = "used_codes"
    
    private fun getMasterKey(context: Context): String {{
        return try {{
            MasterKeys.getOrCreate(MasterKeys.AES256_GCM_SPEC)
        }} catch (e: Exception) {{
            Log.e(TAG, "فشل في إنشاء مفتاح التشفير", e)
            throw e
        }}
    }}
    
    fun getEncryptedPrefs(context: Context): EncryptedSharedPreferences {{
        val masterKeyAlias = getMasterKey(context)
        
        return EncryptedSharedPreferences.create(
            SHARED_PREFS_NAME,
            masterKeyAlias,
            context,
            EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
            EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM
        ) as EncryptedSharedPreferences
    }}
    
    fun isValidCodeFormat(code: String): Boolean {{
        val pattern = "[A-Z0-9]{{4}}-[A-Z0-9]{{4}}-[A-Z0-9]{{4}}-[A-Z0-9]{{4}}".toRegex()
        return pattern.matches(code)
    }}
    
    fun loadActivationCodesFromAsset(context: Context) {{
        val prefs = getEncryptedPrefs(context)
        val editor = prefs.edit()
        
        try {{
            val inputStream = context.assets.open("activation_codes.csv")
            val bufferedReader = BufferedReader(InputStreamReader(inputStream))
            val codes = mutableListOf<String>()
            
            var line: String? = bufferedReader.readLine()
            while (line != null) {{
                // تنظيف السطر من الفراغات والتأكد من التنسيق الصحيح
                val cleanLine = line.trim()
                if (cleanLine.isNotEmpty()) {{
                    // تقسيم السطر واتخاذ الجزء الأول (الكود)
                    val parts = cleanLine.split(",")
                    if (parts.isNotEmpty()) {{
                        var code = parts[0].trim()
                        
                        // التأكد من وجود الشرطات في المكان الصحيح
                        if (code.length == 19 && code[4] == ',' && code[9] == ',' && code[14] == ',') {{
                            // استبدال الفواصل بشرطات للحصول على التنسيق الصحيح
                            code = code.replace(",", "-")
                        }}
                        
                        // تأكد من أن الكود يتبع التنسيق المطلوب
                        if (isValidCodeFormat(code)) {{
                            codes.add(code)
                        }} else {{
                            Log.w(TAG, "تم تخطي كود غير صالح: ${{code}}")
                        }}
                    }}
                }}
                line = bufferedReader.readLine()
            }}
            
            Log.d(TAG, "تم العثور على ${{codes.size}} أكواد صالحة من إجمالي ${{codes.size + bufferedReader.lines().count()}}")
            
            // حفظ الأكواد في SharedPreferences المشفرة
            val codesString = codes.joinToString(",")
            editor.putString("valid_codes", codesString)
            editor.apply()
            
            Log.d(TAG, "تم تحميل ${{codes.size}} كود تفعيل بنجاح")
            
        }} catch (e: Exception) {{
            e.printStackTrace()
            Log.e(TAG, "خطأ في تحميل أكواد التفعيل: ${{e.message}}")
        }}
    }}
    
    fun isValidActivationCode(context: Context, code: String): Boolean {{
        val prefs = getEncryptedPrefs(context)
        
        // التحقق من التنسيق
        if (!isValidCodeFormat(code)) {{
            Log.w(TAG, "تنسيق كود غير صالح: ${{code}}")
            return false
        }}
        
        // التحقق من الأكواد المستخدمة
        val usedCodes = prefs.getString(USED_CODES_KEY, "")?.split(",")?.filter {{ it.isNotEmpty() }} ?: emptyList()
        if (usedCodes.contains(code)) {{
            Log.w(TAG, "الكود مستخدم مسبقًا: ${{code}}")
            return false
        }}
        
        // التحقق من الكود في القائمة المخزنة
        val validCodes = prefs.getString("valid_codes", "")?.split(",")?.filter {{ it.isNotEmpty() }} ?: emptyList()
        val isValid = validCodes.contains(code)
        
        if (!isValid) {{
            Log.w(TAG, "الكود غير موجود في القائمة: ${{code}}")
            Log.d(TAG, "الأكواد الصالحة: ${{validCodes.joinToString(", ")}}")
        }}
        
        return isValid
    }}
    
    fun activateCode(context: Context, code: String) {{
        val prefs = getEncryptedPrefs(context)
        val editor = prefs.edit()
        
        // تخزين الكود المستخدم
        val usedCodes = (prefs.getString(USED_CODES_KEY, "")?.split(",")?.filter {{ it.isNotEmpty() }}?.toMutableList() 
            ?: mutableListOf()).apply {{
            add(code)
        }}.joinToString(",")
        editor.putString(USED_CODES_KEY, usedCodes)
        
        // تحديد تاريخ انتهاء الصلاحية (30 يومًا)
        val expiry = System.currentTimeMillis() + (30 * 24 * 60 * 60 * 1000)
        editor.putLong(EXPIRY_KEY, expiry)
        editor.putBoolean(CODE_KEY, true)
        
        editor.apply()
        
        Log.d(TAG, "تم تفعيل الكود بنجاح: ${{code}}")
    }}
    
    fun isSubscriptionValid(context: Context): Boolean {{
        val prefs = getEncryptedPrefs(context)
        val active = prefs.getBoolean(CODE_KEY, false)
        val expiry = prefs.getLong(EXPIRY_KEY, 0)
        
        if (!active) {{
            Log.d(TAG, "الاشتراك غير نشط")
            return false
        }}
        
        if (System.currentTimeMillis() >= expiry) {{
            Log.d(TAG, "انتهت صلاحية الاشتراك")
            return false
        }}
        
        return true
    }}
}}
'''
    
    # إنشاء النسخة الاحتياطية وتحديث الملف
    backup_file(code_utils_path)
    return replace_file_content(code_utils_path, code_utils_content)

def fix_login_activity():
    """إصلاح ملف LoginActivity.kt"""
    print_header("2. إصلاح ملف LoginActivity.kt")
    
    package_name = "com.example.futuristicapp"
    login_activity_path = f"app/src/main/java/{package_name.replace('.', '/')}/LoginActivity.kt"
    
    if not os.path.exists(login_activity_path):
        print(f" ✗ ملف غير موجود: {login_activity_path}")
        return False
    
    # إنشاء نسخة احتياطية
    backup_file(login_activity_path)
    
    # قراءة المحتوى الحالي
    with open(login_activity_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # إصلاح دالة الإدخال للكود
    fixed_content = re.sub(
        r'val code = codeInput\.text\?\.toString\(\)\?\.trim\(\) \?: ""',
        'val code = codeInput.text?.toString()?.trim()?.replace(" ", "").uppercase() ?: ""',
        content
    )
    
    # إضافة تسجيلات للتصحيح إذا لم تكن موجودة
    if "Log.d" not in content:
        fixed_content = re.sub(
            r'if \(CodeUtils\.isValidActivationCode\(this, code\)\) {',
            'Log.d("LoginActivity", "جرب تفعيل الكود: $code")\n            if (CodeUtils.isValidActivationCode(this, code)) {',
            fixed_content
        )
    
    # حفظ المحتوى المُصلح
    return replace_file_content(login_activity_path, fixed_content)

def verify_codes_file():
    """التحقق من ملف الأكواد وتنسيقه بشكل صحيح"""
    print_header("3. التحقق من ملف الأكواد")
    
    codes_file = "app/src/main/assets/activation_codes.csv"
    
    if not os.path.exists(codes_file):
        print(f" ✗ ملف الأكواد غير موجود: {codes_file}")
        print("   يرجى التأكد من وجود ملف الأكواد في المجلد الصحيح")
        return False
    
    # إنشاء نسخة احتياطية
    backup_file(codes_file)
    
    try:
        # قراءة المحتوى الحالي
        with open(codes_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # تنظيف المحتوى وتنسيقه
        cleaned_lines = []
        valid_count = 0
        
        for line in lines:
            # إزالة الفراغات الزائدة
            clean_line = line.strip()
            
            # تخطي الأسطر الفارغة
            if not clean_line:
                continue
                
            # تقسيم السطر
            parts = clean_line.split(",")
            if len(parts) > 0:
                code = parts[0].strip()
                
                # تصحيح التنسيق إذا لزم الأمر
                if len(code) == 16 and code.isalnum():
                    # إضافة الشرطات إذا كان الكود بدونها
                    code = f"{code[0:4]}-{code[4:8]}-{code[8:12]}-{code[12:16]}"
                elif len(code) == 19:
                    # التأكد من أن الشرطات في المكان الصحيح
                    if code[4] != '-' or code[9] != '-' or code[14] != '-':
                        code = f"{code[0:4]}-{code[5:9]}-{code[10:14]}-{code[15:19]}"
                
                # التأكد من أن الكود يتبع التنسيق الصحيح
                if len(code) == 19 and code[4] == '-' and code[9] == '-' and code[14] == '-':
                    status = "Available" if len(parts) < 2 else parts[1].strip()
                    cleaned_lines.append(f"{code},{status}\n")
                    valid_count += 1
        
        # حفظ المحتوى المُنقح
        with open(codes_file, 'w', encoding='utf-8') as f:
            f.writelines(cleaned_lines)
        
        print(f" ✓ تم تنظيف ملف الأكواد: {valid_count} كود صالح")
        print(f"   مثال على الكود الأول: {cleaned_lines[0].strip() if cleaned_lines else 'لا يوجد أكواد'}")
        return True
    
    except Exception as e:
        print(f" ✗ فشل تنظيف ملف الأكواد: {str(e)}")
        return False

def add_debug_logcat_instructions():
    """إضافة تعليمات لعرض سجلات التصحيح"""
    print_header("4. إضافة تعليمات لعرض سجلات التصحيح")
    
    instructions = """
============================================
كيفية عرض سجلات التصحيح (للتأكد من عمل الأكواد)
============================================

1. تأكد من توصيل جهازك بالكمبيوتر وتفعيل وضع المطورين
2. افتح تطبيقك وحاول تفعيل كود
3. في الطرفية، شغل الأمر التالي لعرض السجلات:

   adb logcat | grep -E 'CodeUtils|LoginActivity'

4. ستظهر لك سجلات توضح:
   - عدد الأكواد التي تم تحميلها
   - ما إذا كان الكود موجودًا في القائمة
   - أسباب رفض الكود (إن وجدت)

5. مثال على السجلات الناجحة:
   D/CodeUtils: تم تحميل 2000 كود تفعيل
   D/LoginActivity: جرب تفعيل الكود: ABCD-EFGH-IJKL-MNOP
   D/CodeUtils: الكود موجود في القائمة
   D/CodeUtils: تم تفعيل الكود بنجاح: ABCD-EFGH-IJKL-MNOP

6. إذا استمرت المشكلة، شغل هذا الأمر للحصول على سجلات مفصلة:
   adb logcat -v threadtime > debug_log.txt
============================================
"""
    print(instructions)
    
    # حفظ التعليمات في ملف
    with open("DEBUG_INSTRUCTIONS.txt", "w", encoding='utf-8') as f:
        f.write(instructions)
    
    print(" ✓ تم حفظ التعليمات في ملف DEBUG_INSTRUCTIONS.txt")
    return True

def main():
    print_header("بدء إصلاح مشكلة أكواد التفعيل")
    
    # 1. إصلاح ملف CodeUtils.kt
    if not fix_code_utils():
        print(" ✗ فشل إصلاح ملف CodeUtils.kt")
        print("   يرجى التحقق من المسار والصلاحيات")
    
    # 2. إصلاح ملف LoginActivity.kt
    if not fix_login_activity():
        print(" ✗ فشل إصلاح ملف LoginActivity.kt")
        print("   قد تحتاج إلى التعديل اليدوي")
    
    # 3. التحقق من ملف الأكواد
    if not verify_codes_file():
        print(" ✗ فشل التحقق من ملف الأكواد")
        print("   يرجى التأكد من وجود الملف وتنسيقه الصحيح")
    
    # 4. إضافة تعليمات التصحيح
    add_debug_logcat_instructions()
    
    print_header("اكتمل إصلاح مشكلة أكواد التفعيل")
    print("\nلبناء المشروع الآن، قم بتشغيل:")
    print("   ./gradlew clean")
    print("   ./gradlew assembleDebug")
    print("\nللحصول على مساعدة إضافية، راجع ملف DEBUG_INSTRUCTIONS.txt")
    print("الذي يحتوي على تعليمات لعرض سجلات التصحيح")

if __name__ == "__main__":
    main()
