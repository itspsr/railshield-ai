package cloud.railshield.demo

import android.app.Activity
import android.os.Bundle
import android.content.Intent
import android.graphics.Color
import android.widget.*
import android.view.ViewGroup
import android.util.Base64
import com.google.zxing.integration.android.IntentIntegrator
import org.bouncycastle.math.ec.rfc8032.Ed25519
import org.json.JSONObject

class MainActivity : Activity() {
    private lateinit var input: EditText
    private lateinit var result: TextView
    private lateinit var fixture: JSONObject
    private val mint = Color.parseColor("#65ECC0")
    private fun decode(s:String)=Base64.decode(s,Base64.URL_SAFE or Base64.NO_PADDING or Base64.NO_WRAP)
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        fixture=JSONObject(assets.open("sample.json").bufferedReader().use{it.readText()})
        val sc=ScrollView(this)
        val lay=LinearLayout(this).apply {orientation=LinearLayout.VERTICAL;setPadding(24,48,24,48);setBackgroundColor(Color.parseColor("#09121E"))}
        fun label(s:String,size:Float):TextView=TextView(this).apply{text=s;textSize=size;setTextColor(Color.WHITE);setPadding(0,12,0,12)}
        fun button(s:String,action:()->Unit){lay.addView(Button(this).apply{text=s;setTextColor(mint);setOnClickListener{action()}})}
        lay.addView(label("RailShield AI",32f));lay.addView(label("DEMO ONLY • Not valid for travel",16f))
        lay.addView(label("Offline credential verification",23f))
        input=EditText(this).apply{hint="Paste an RS-DEMO token";setTextColor(Color.WHITE);minLines=3}
        lay.addView(input,ViewGroup.LayoutParams(-1,-2))
        button("Load signed sample"){input.setText(fixture.getString("token"))}
        button("Load altered sample"){input.setText(fixture.getString("altered"))}
        button("Scan demo QR"){IntentIntegrator(this).setDesiredBarcodeFormats(IntentIntegrator.QR_CODE).setPrompt("Scan a RailShield demonstration QR").setBeepEnabled(false).initiateScan()}
        button("Verify credential"){verify(input.text.toString().trim())}
        result=label("Ready to verify",20f);lay.addView(result)
        button("Reset device scan history"){getSharedPreferences("scans",MODE_PRIVATE).edit().clear().apply();result.text="Local history cleared"}
        lay.addView(label("Only the bundled demonstration issuer is trusted. A valid signature does not establish travel authorization.",14f))
        sc.addView(lay);setContentView(sc)
    }
    @Deprecated("ZXing legacy Activity result")
    override fun onActivityResult(requestCode:Int,resultCode:Int,data:Intent?) {
        val scan=IntentIntegrator.parseActivityResult(requestCode,resultCode,data)
        if(scan!=null){scan.contents?.let{input.setText(it);verify(it)}} else super.onActivityResult(requestCode,resultCode,data)
    }
    private fun verify(token:String){
        try {
            require(token.length<=4096)
            val x=token.split(".");require(x.size==3&&x[0]=="RS-DEMO")
            val body=decode(x[1]);val sig=decode(x[2]);val key=decode(fixture.getString("public_key"))
            require(sig.size==64&&key.size==32&&Ed25519.verify(sig,0,key,0,body,0,body.size))
            val p=JSONObject(String(body,Charsets.UTF_8))
            require(p.getString("scope")=="DEMO_ONLY"&&p.length()==4)
            val id=p.getString("id");val route=p.getString("route")
            if(p.getLong("exp")<=System.currentTimeMillis()/1000){result.text="EXPIRED • Demo credential";result.setTextColor(Color.YELLOW);return}
            val prefs=getSharedPreferences("scans",MODE_PRIVATE)
            val repeat=prefs.getBoolean(id,false);prefs.edit().putBoolean(id,true).apply()
            result.text=(if(repeat)"DUPLICATE • Manual review" else "VALID • Signature verified")+"\n"+route
            result.setTextColor(if(repeat)Color.YELLOW else mint)
        } catch(e:Exception){result.text="INVALID • Untrusted or altered demo credential";result.setTextColor(Color.parseColor("#FF9B9B"))}
    }
}
