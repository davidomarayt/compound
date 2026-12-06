import { test } from 'node:test';
import assert from 'node:assert/strict';
import { subscriptionPayload, createHandler } from '../api/subscribe.mjs';
const body = {email: 'reader@example.test', consent: true, website: '', placement: 'tool', topic: 'pia'};
test('single opt-in, welcome request and broad attribution', () => {
  const p = subscriptionPayload(body);
  assert.equal(p.double_opt_override,'off');
  assert.equal(p.send_welcome_email,true);
  assert.equal(p.reactivate_existing,false);
  assert.equal(p.utm_campaign,'compound_club_pia');
  assert.equal(p.utm_content,'tool');
  assert.equal(subscriptionPayload({...body,topic:'health-condition',placement:'private-page'}).utm_campaign,'compound_club_general');
  assert.equal(subscriptionPayload({...body,consent:false}),null);
  assert.equal(subscriptionPayload({...body,website:'bot'}),null);
  assert.equal(subscriptionPayload({...body,email:'invalid'}),null);
});
const response = () => ({headers:{},code:0,payload:null,setHeader(k,v){this.headers[k]=v;},status(c){this.code=c;return this;},json(p){this.payload=p;return this;},end(){return this;}});
test('handler never exposes subscriber details or sends unconsented requests', async () => {
  let calls=0;
  const handler=createHandler({env:{BEEHIIV_API_KEY:'fake',BEEHIIV_PUBLICATION_ID:'pub_test'},allowRate:()=>true,
    fetcher:async (url,options)=>{calls++;assert.equal(JSON.parse(options.body).double_opt_override,'off');return {ok:true,json:async()=>({data:{id:'sub_test',email:body.email,status:'active'}})};}});
  const request={headers:{origin:'https://compound.ie'},method:'POST',body};
  let res=response(); await handler({...request,body:{...body,consent:false}},res); assert.equal(res.code,400); assert.equal(calls,0);
  res=response(); await handler({...request,headers:{origin:'https://other.example'}},res); assert.equal(res.code,403); assert.equal(calls,0);
  res=response(); await handler({...request,method:'OPTIONS'},res); assert.equal(res.code,204); assert.equal(calls,0);
  res=response(); await handler(request,res); assert.deepEqual(res.payload,{ok:true,subscription_status:'active'}); assert.equal(calls,1);
});
test('provider failures and throttling are not successful subscriptions',async()=>{
  const request={headers:{origin:'https://compound.ie'},method:'POST',body};
  const env={BEEHIIV_API_KEY:'fake',BEEHIIV_PUBLICATION_ID:'pub_test'};
  let res=response(); await createHandler({env,allowRate:()=>false,fetcher:()=>{throw Error('must not fetch');}})(request,res);assert.equal(res.code,429);
  res=response();await createHandler({env,allowRate:()=>true,fetcher:async()=>({ok:true,json:async()=>({data:{id:'sub_test',status:'inactive'}})})})(request,res);assert.equal(res.code,502);
  res=response();await createHandler({env,allowRate:()=>true,fetcher:async()=>({ok:false,status:429})})(request,res);assert.equal(res.code,429);
});
