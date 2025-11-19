"""Seed initial data into the database"""
import asyncio
from dependencies import get_database
from models import FAQ, Stats


async def seed_faqs():
    """Seed FAQ data"""
    db = await get_database()
    
    # Check if FAQs already exist
    existing_faqs = await db.faqs.count_documents({})
    if existing_faqs > 0:
        print("FAQs already exist, skipping...")
        return
    
    faqs = [
        FAQ(
            question="Is remote access really free for a lifetime?",
            answer="Yes! Our Mikrotik remote access service is completely free for a lifetime with no hidden costs or obligations. You can enjoy secure and convenient access to your Mikrotik devices without any subscription fees.",
            order=1
        ),
        FAQ(
            question="What devices are supported?",
            answer="Our remote access service is compatible with all Mikrotik devices. Whether you're managing a single router or an entire network, you can access your devices remotely with ease.",
            order=2
        ),
        FAQ(
            question="How secure is the remote access?",
            answer="We prioritize your security. Our service uses advanced encryption and secure protocols to ensure that your remote connections to Mikrotik devices are safe from unauthorized access.",
            order=3
        ),
        FAQ(
            question="Do I need to update the application regularly?",
            answer="Our platform automatically receives updates to ensure you have the latest features and security enhancements. There's no need for manual updates; everything is handled seamlessly in the background.",
            order=4
        )
    ]
    
    await db.faqs.insert_many([faq.model_dump() for faq in faqs])
    print(f"Seeded {len(faqs)} FAQs")


async def seed_stats():
    """Seed initial stats"""
    db = await get_database()
    
    # Check if stats already exist
    existing_stats = await db.stats.count_documents({})
    if existing_stats > 0:
        print("Stats already exist, skipping...")
        return
    
    stats = Stats()
    await db.stats.insert_one(stats.model_dump())
    print("Seeded initial stats")


async def main():
    print("Seeding database...")
    await seed_faqs()
    await seed_stats()
    print("Database seeding complete!")


if __name__ == "__main__":
    asyncio.run(main())