(function(){
"use strict";
var cfg=window.SRIDHA_ADMIN_CONFIG||{};
if(!window.supabase||!cfg.SUPABASE_URL||!cfg.SUPABASE_ANON_KEY){window.sridhaPlatform={ready:false,error:"Authentication service is not configured."};return;}
var client=window.supabase.createClient(cfg.SUPABASE_URL,cfg.SUPABASE_ANON_KEY,{auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:true}});
window.sridhaPlatform={
 ready:true,client:client,
 getUser:async function(){var r=await client.auth.getUser();if(r.error)throw r.error;return r.data.user;},
 requireUser:async function(){var u=await this.getUser();if(!u)throw new Error("Please sign in first to use this feature.");return u;},
 profile:async function(user){var existing=await client.from("profiles").select("user_id").eq("user_id",user.id).maybeSingle();if(existing.error)throw existing.error;if(!existing.data){var name=(user.user_metadata&&user.user_metadata.display_name)||user.email||"Learner";var created=await client.from("profiles").insert({user_id:user.id,display_name:name});if(created.error&&created.error.code!=="23505")throw created.error;}},
 escape: function(value){return String(value??"").replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}
};
})();