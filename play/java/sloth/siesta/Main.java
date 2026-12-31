package sloth.siesta;

import android.app.Activity;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.WindowInsets;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

/** Google Play version: shows the game packed inside the app. No internet, no updater (Play does the updates). */
public class Main extends Activity implements ValueCallback<String> {
  static final String BACK = "(()=>{const d=[...document.querySelectorAll('dialog[open]')],t=document.getElementById('sure');"
      + "if(d.length){(t.open?t:d.pop()).close();return 1}if(location.hash==='#play'){location.hash='home';return 1}return 0})()";
  private WebView web;
  private FrameLayout root;

  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    root = new FrameLayout(this);
    web = new WebView(this);
    web.setBackgroundColor(Color.TRANSPARENT);
    web.setVerticalScrollBarEnabled(false);
    web.setOverScrollMode(View.OVER_SCROLL_NEVER);
    web.getSettings().setJavaScriptEnabled(true);
    web.getSettings().setDomStorageEnabled(true);
    web.setWebViewClient(new WebViewClient() {
      @Override public boolean shouldOverrideUrlLoading(WebView v, String url) { return !url.startsWith("file:///android_asset/"); }
    });
    web.addJavascriptInterface(new Droid(), "Droid");
    root.addView(web, new FrameLayout.LayoutParams(-1, -1));
    // Newer Android draws apps behind the status and navigation bars, so keep the game clear of them, the camera and the keyboard
    root.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
      @Override public WindowInsets onApplyWindowInsets(View v, WindowInsets w) {
        int[] p = edges(w);
        v.setPadding(p[0], p[1], p[2], p[3]);
        return w.consumeSystemWindowInsets();
      }
    });
    setContentView(root);
    web.loadUrl("file:///android_asset/index.html");
  }

  @SuppressWarnings("deprecation")
  static int[] edges(WindowInsets w) {
    if (Build.VERSION.SDK_INT >= 30) try {
      Object i = WindowInsets.class.getMethod("getInsets", int.class).invoke(w, 1 | 2 | 4 | 8 | 128); // system bars, keyboard, camera cutout
      Class<?> c = i.getClass();
      return new int[] {c.getField("left").getInt(i), c.getField("top").getInt(i), c.getField("right").getInt(i), c.getField("bottom").getInt(i)};
    } catch (Exception e) { /* fall through to the older way */ }
    return new int[] {w.getSystemWindowInsetLeft(), w.getSystemWindowInsetTop(), w.getSystemWindowInsetRight(), w.getSystemWindowInsetBottom()};
  }

  @Override protected void onPause() { super.onPause(); web.onPause(); }
  @Override protected void onResume() { super.onResume(); web.onResume(); }
  @Override protected void onDestroy() { super.onDestroy(); web.destroy(); }

  // Back closes a popup, then leaves a puzzle for the home page, then leaves the app.
  @Override public void onBackPressed() { web.evaluateJavascript(BACK, this); }
  @Override public void onReceiveValue(String v) { if (!"1".equals(v)) finish(); }

  private class Droid {
    @JavascriptInterface public void bar(final int color, final boolean light) {
      runOnUiThread(new Runnable() { @SuppressWarnings("deprecation") public void run() {
        root.setBackgroundColor(color);
        getWindow().setStatusBarColor(color);
        getWindow().setNavigationBarColor(color);
        getWindow().getDecorView().setSystemUiVisibility(light ? 0x2010 : 0); // dark icons on light bars
      } });
    }
  }
}
