package com.example.futuristicapp

import android.content.Intent
import android.os.Bundle
import android.text.Editable
import android.text.TextWatcher
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import com.google.android.material.textfield.TextInputEditText

class LoginActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_login)

        val codeInput = findViewById<TextInputEditText>(R.id.codeInput)
        val activateBtn = findViewById<android.widget.Button>(R.id.activateBtn)

        // إضافة تنسيق تلقائي للكود (XXXX-XXXX-XXXX-XXXX)
        codeInput.addTextChangedListener(object : TextWatcher {
            private var isUpdating = false
            private val dash = "-"

            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}

            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {
                if (isUpdating) return
                isUpdating = true

                val cleanString = s?.toString()?.replace(dash, "")
                val formatted = StringBuilder()

                cleanString?.let {
                    for (i in it.indices) {
                        if (i > 0 && i % 4 == 0) {
                            formatted.append(dash)
                        }
                        formatted.append(it[i])
                    }
                }

                // الحد الأقصى 19 حرف (16 حرف + 3 شرطات)
                if (formatted.length > 19) {
                    formatted.delete(19, formatted.length)
                }

                codeInput.setText(formatted.toString())
                codeInput.setSelection(formatted.length)

                isUpdating = false
            }

            override fun afterTextChanged(s: Editable?) {}
        })

        activateBtn.setOnClickListener {
            val code = codeInput.text?.toString()?.trim() ?: ""
            
            if (CodeUtils.isValidActivationCode(this, code)) {
                CodeUtils.activateCode(this, code)
                proceedToMain()
            } else {
                Toast.makeText(this, "كود التفعيل غير صحيح أو مستخدم مسبقًا", Toast.LENGTH_SHORT).show()
            }
        }
    }

    private fun proceedToMain() {
        val intent = Intent(this, MainActivity::class.java)
        startActivity(intent)
        finish()
    }
}
