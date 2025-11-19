"""
Test script for SkillRepository functionality.
Tests all methods including get_or_create, search, and get_skill_frequency.
"""

import sys
from models.database import DatabaseManager
from repositories.skill_repository import SkillRepository

def test_skill_repository():
    """Test SkillRepository methods"""
    print("Testing SkillRepository...")
    
    # Initialize database
    db_manager = DatabaseManager('sqlite:///test_skill_repo.db')
    db_manager.create_tables()
    
    # Get session
    session = db_manager.get_session()
    
    try:
        # Initialize repository
        skill_repo = SkillRepository(session)
        
        # Test 1: get_or_create_skill (create new)
        print("\n1. Testing get_or_create_skill (create new)...")
        skill1 = skill_repo.get_or_create_skill(
            name="Python",
            normalized_name="python",
            category="technical"
        )
        print(f"   ✓ Created skill: {skill1.name} (ID: {skill1.id})")
        
        # Test 2: get_or_create_skill (get existing)
        print("\n2. Testing get_or_create_skill (get existing)...")
        skill1_again = skill_repo.get_or_create_skill(
            name="Python",
            normalized_name="python",
            category="technical"
        )
        assert skill1.id == skill1_again.id, "Should return same skill"
        print(f"   ✓ Retrieved existing skill: {skill1_again.name}")
        
        # Test 3: Create more skills
        print("\n3. Creating additional skills...")
        skills_data = [
            ("JavaScript", "javascript", "technical"),
            ("Java", "java", "technical"),
            ("Communication", "communication", "soft_skill"),
            ("AWS Certified", "aws certified", "certification"),
        ]
        
        for name, norm_name, category in skills_data:
            skill = skill_repo.get_or_create_skill(name, norm_name, category)
            print(f"   ✓ Created: {skill.name} ({skill.category})")
        
        # Test 4: search_skills (partial match)
        print("\n4. Testing search_skills (partial match)...")
        results = skill_repo.search_skills(query="java")
        print(f"   ✓ Found {len(results)} skills matching 'java':")
        for skill in results:
            print(f"      - {skill.name}")
        
        # Test 5: search_skills (by category)
        print("\n5. Testing search_skills (by category)...")
        tech_skills = skill_repo.search_skills(category="technical")
        print(f"   ✓ Found {len(tech_skills)} technical skills:")
        for skill in tech_skills:
            print(f"      - {skill.name}")
        
        # Test 6: search_skills (exact match)
        print("\n6. Testing search_skills (exact match)...")
        exact_results = skill_repo.search_skills(query="python", exact_match=True)
        print(f"   ✓ Found {len(exact_results)} exact matches for 'python'")
        
        # Test 7: get_by_id
        print("\n7. Testing get_by_id...")
        retrieved_skill = skill_repo.get_by_id(skill1.id)
        assert retrieved_skill is not None
        print(f"   ✓ Retrieved skill by ID: {retrieved_skill.name}")
        
        # Test 8: get_by_normalized_name
        print("\n8. Testing get_by_normalized_name...")
        retrieved_skill = skill_repo.get_by_normalized_name("javascript")
        assert retrieved_skill.name == "JavaScript"
        print(f"   ✓ Retrieved skill by normalized name: {retrieved_skill.name}")
        
        # Test 9: list_all
        print("\n9. Testing list_all...")
        all_skills = skill_repo.list_all()
        print(f"   ✓ Listed {len(all_skills)} total skills")
        
        # Test 10: list_all with category filter
        print("\n10. Testing list_all with category filter...")
        soft_skills = skill_repo.list_all(category="soft_skill")
        print(f"   ✓ Listed {len(soft_skills)} soft skills")
        
        # Test 11: get_categories
        print("\n11. Testing get_categories...")
        categories = skill_repo.get_categories()
        print(f"   ✓ Found categories: {', '.join(categories)}")
        
        # Test 12: count
        print("\n12. Testing count...")
        total_count = skill_repo.count()
        tech_count = skill_repo.count(category="technical")
        print(f"   ✓ Total skills: {total_count}")
        print(f"   ✓ Technical skills: {tech_count}")
        
        # Test 13: update
        print("\n13. Testing update...")
        updated_skill = skill_repo.update(
            skill_id=skill1.id,
            name="Python 3",
            commit=True
        )
        assert updated_skill.name == "Python 3"
        print(f"   ✓ Updated skill name to: {updated_skill.name}")
        
        # Test 14: get_skill_frequency (without associations)
        print("\n14. Testing get_skill_frequency...")
        # Note: This will return empty or zero counts since we haven't created
        # any resume or job associations
        freq_results = skill_repo.get_skill_frequency(source='all', limit=10)
        print(f"   ✓ Frequency query executed (returned {len(freq_results)} results)")
        if freq_results:
            for result in freq_results[:3]:
                print(f"      - {result['name']}: {result['count']} occurrences")
        else:
            print("      (No frequency data - no resume/job associations yet)")
        
        # Test 15: delete
        print("\n15. Testing delete...")
        # Create a temporary skill to delete
        temp_skill = skill_repo.get_or_create_skill(
            name="Temporary Skill",
            normalized_name="temporary skill",
            category="technical"
        )
        deleted = skill_repo.delete(temp_skill.id)
        assert deleted == True
        print(f"   ✓ Deleted temporary skill")
        
        # Verify deletion
        deleted_skill = skill_repo.get_by_id(temp_skill.id)
        assert deleted_skill is None
        print(f"   ✓ Verified skill was deleted")
        
        print("\n" + "="*60)
        print("✓ All SkillRepository tests passed!")
        print("="*60)
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        session.close()
        # Clean up test database
        import os
        try:
            if os.path.exists('test_skill_repo.db'):
                os.remove('test_skill_repo.db')
                print("\nCleaned up test database")
        except PermissionError:
            print("\nNote: Could not delete test database (file in use)")
    
    return True

if __name__ == "__main__":
    success = test_skill_repository()
    sys.exit(0 if success else 1)
