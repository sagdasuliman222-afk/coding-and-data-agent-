import asyncio
async def main():
    # سنبدأ بالطلب من عميل البيانات مباشرة
    prompt = "لدي ملف مبيعات وتريد حساب المتوسط، اكتب كود بايثون لتوليد رسم بياني ترحيبي."
    
    print(f"User: {prompt}\n")
    
    # تشغيل العميل الرئيسي
    result = await Runner.run(data_agent, prompt)
    print(f"Agent Finished: {result.text}")

# تشغيل التطبيق
if __name__ == "__main__":
    asyncio.run(main())