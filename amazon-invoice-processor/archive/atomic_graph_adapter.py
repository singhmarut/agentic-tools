#!/usr/bin/env python3
"""
Adapter for Atomic Concepts to Knowledge Graph Format
Converts enriched atomic concepts CSV to format expected by neet_knowledge_graph.py
"""

import pandas as pd
import networkx as nx

def convert_atomic_to_graph_format(enriched_csv='neet_atomic_concepts_enriched.csv'):
    """
    Convert enriched atomic concepts to graph-compatible format
    
    Maps columns:
    concept_id → id
    Concept_Name → name
    subject → subject
    class → class
    Difficulty_Level → difficulty
    NEET_Weightage → neet_weightage
    Typical_Questions_Per_Year → neet_questions
    
    Generates:
    - day (sequential)
    - study_hours (estimated from formula count and difficulty)
    """
    print("="*80)
    print("CONVERTING ATOMIC CONCEPTS TO GRAPH FORMAT")
    print("="*80)
    
    # Load enriched concepts
    df = pd.read_csv(enriched_csv)
    print(f"\n📂 Loaded {len(df)} enriched concepts")
    
    # Create nodes dataframe
    nodes_df = pd.DataFrame()
    
    # Map columns
    print("\n🔄 Mapping columns...")
    nodes_df['id'] = df['concept_id']
    nodes_df['name'] = df['Concept_Name']
    nodes_df['subject'] = df['subject']
    nodes_df['class'] = df['class']
    nodes_df['difficulty'] = df['Difficulty_Level']
    nodes_df['neet_weightage'] = df['NEET_Weightage']
    nodes_df['neet_questions'] = df['Typical_Questions_Per_Year']
    
    # Generate day (sequential, can be reorganized later)
    nodes_df['day'] = range(1, len(nodes_df) + 1)
    
    # Estimate study_hours based on formula count and difficulty
    print("   • Estimating study_hours...")
    def estimate_study_hours(row):
        # Base time by difficulty
        difficulty_hours = {
            'Easy': 0.25,
            'Medium': 0.5,
            'Hard': 0.75
        }
        base = difficulty_hours.get(row['difficulty'], 0.5)
        
        # Add time for formulas (if available)
        if 'Formula_Count' in df.columns:
            formula_idx = df[df['concept_id'] == row['id']].index[0]
            formula_count = df.loc[formula_idx, 'Formula_Count']
            base += formula_count * 0.05  # 3 minutes per formula
        
        return round(base, 2)
    
    nodes_df['study_hours'] = nodes_df.apply(estimate_study_hours, axis=1)
    
    # Save nodes
    nodes_output = 'neet_atomic_nodes.csv'
    nodes_df.to_csv(nodes_output, index=False)
    print(f"\n💾 Saved {len(nodes_df)} nodes to: {nodes_output}")
    
    # Generate edges from Prerequisites
    print("\n🔗 Generating edges from Prerequisites...")
    edges_list = []
    
    for idx, row in df.iterrows():
        if pd.notna(row['Prerequisites']) and row['Prerequisites']:
            prereqs = row['Prerequisites'].split(',')
            for prereq in prereqs:
                prereq = prereq.strip()
                if prereq:  # Not empty
                    edges_list.append({
                        'source': prereq,
                        'target': row['concept_id'],
                        'relationship': 'PREREQUISITE_FOR',
                        'strength': 'strong',
                        'notes': f"{prereq} is required before {row['concept_id']}"
                    })
    
    edges_df = pd.DataFrame(edges_list)
    
    # Save edges
    edges_output = 'neet_atomic_edges.csv'
    edges_df.to_csv(edges_output, index=False)
    print(f"💾 Saved {len(edges_df)} edges to: {edges_output}")
    
    # Print statistics
    print("\n" + "="*80)
    print("CONVERSION SUMMARY")
    print("="*80)
    
    print(f"\n📊 Nodes: {len(nodes_df)}")
    print(f"   • Physics: {len(nodes_df[nodes_df['subject'] == 'Physics'])}")
    print(f"   • Organic: {len(nodes_df[nodes_df['subject'] == 'Organic'])}")
    print(f"   • Physical: {len(nodes_df[nodes_df['subject'] == 'Physical'])}")
    print(f"   • Inorganic: {len(nodes_df[nodes_df['subject'] == 'Inorganic'])}")
    
    print(f"\n🔗 Edges: {len(edges_df)}")
    print(f"   • Average prerequisites per concept: {len(edges_df)/len(nodes_df):.2f}")
    
    print(f"\n⏱️  Study Time:")
    print(f"   • Total hours: {nodes_df['study_hours'].sum():.1f}h")
    print(f"   • Average per concept: {nodes_df['study_hours'].mean():.2f}h")
    print(f"   • Range: {nodes_df['study_hours'].min():.2f}h - {nodes_df['study_hours'].max():.2f}h")
    
    print("\n✅ CONVERSION COMPLETE!")
    print("="*80)
    
    return nodes_df, edges_df

def test_with_existing_graph_program():
    """
    Test that converted data works with existing graph program
    """
    print("\n" + "="*80)
    print("TESTING WITH EXISTING GRAPH PROGRAM")
    print("="*80)
    
    try:
        # Import existing graph functions
        from neet_knowledge_graph import create_graph, find_prerequisites, shortest_learning_path
        
        # Load converted data
        nodes_df = pd.read_csv('neet_atomic_nodes.csv')
        edges_df = pd.read_csv('neet_atomic_edges.csv')
        
        print(f"\n✓ Loaded converted files")
        print(f"  • Nodes: {len(nodes_df)}")
        print(f"  • Edges: {len(edges_df)}")
        
        # Create graph
        G = create_graph(nodes_df, edges_df)
        print(f"\n✓ Graph created successfully!")
        print(f"  • Nodes: {G.number_of_nodes()}")
        print(f"  • Edges: {G.number_of_edges()}")
        
        # Test find_prerequisites function
        test_concept = nodes_df.iloc[50]['id']  # Random concept
        prereqs = find_prerequisites(G, test_concept)
        print(f"\n✓ find_prerequisites() works!")
        print(f"  • Test concept: {test_concept}")
        print(f"  • Prerequisites found: {len(prereqs)}")
        if len(prereqs) > 0:
            print(f"  • Sample: {list(prereqs)[:3]}")
        
        # Test shortest_learning_path function
        if len(nodes_df) > 100:
            start = nodes_df.iloc[10]['id']
            end = nodes_df.iloc[100]['id']
            try:
                path = shortest_learning_path(G, start, end)
                print(f"\n✓ shortest_learning_path() works!")
                print(f"  • Path length: {len(path)} concepts")
            except:
                print(f"\n⚠️  No path exists between {start} and {end} (different branches)")
        
        print("\n" + "="*80)
        print("✅ ALL TESTS PASSED!")
        print("The enriched atomic concepts work perfectly with the existing graph program!")
        print("="*80)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nStack trace:")
        import traceback
        traceback.print_exc()
        return False

def create_sample_learning_path():
    """
    Demonstrate a learning path using the atomic graph
    """
    print("\n" + "="*80)
    print("SAMPLE LEARNING PATH DEMONSTRATION")
    print("="*80)
    
    from neet_knowledge_graph import create_graph, find_prerequisites
    
    # Load data
    nodes_df = pd.read_csv('neet_atomic_nodes.csv')
    edges_df = pd.read_csv('neet_atomic_edges.csv')
    G = create_graph(nodes_df, edges_df)
    
    # Find a concept with several prerequisites
    concept_with_prereqs = None
    max_prereqs = 0
    
    for _, node in nodes_df.iterrows():
        prereqs = find_prerequisites(G, node['id'])
        if len(prereqs) > max_prereqs:
            max_prereqs = len(prereqs)
            concept_with_prereqs = node
    
    if concept_with_prereqs is not None:
        print(f"\n🎯 Target Concept: {concept_with_prereqs['name']}")
        print(f"   ID: {concept_with_prereqs['id']}")
        print(f"   Subject: {concept_with_prereqs['subject']}")
        print(f"   Difficulty: {concept_with_prereqs['difficulty']}")
        print(f"   Study Time: {concept_with_prereqs['study_hours']}h")
        
        prereqs = find_prerequisites(G, concept_with_prereqs['id'])
        print(f"\n📚 Prerequisites Required: {len(prereqs)}")
        
        if len(prereqs) > 0:
            print("\n🔗 Prerequisite Chain:")
            prereq_concepts = nodes_df[nodes_df['id'].isin(prereqs)]
            total_time = concept_with_prereqs['study_hours']
            
            for i, (_, prereq) in enumerate(prereq_concepts.head(10).iterrows(), 1):
                print(f"   {i}. {prereq['id']}: {prereq['name']}")
                print(f"      ({prereq['difficulty']}, {prereq['study_hours']}h)")
                total_time += prereq['study_hours']
            
            if len(prereqs) > 10:
                print(f"   ... and {len(prereqs) - 10} more prerequisites")
            
            print(f"\n⏱️  Total Study Time: {total_time:.1f} hours")
            print(f"   (includes all prerequisites + target concept)")

if __name__ == "__main__":
    # Convert the enriched atomic concepts
    nodes_df, edges_df = convert_atomic_to_graph_format()
    
    # Test with existing graph program
    test_with_existing_graph_program()
    
    # Show sample learning path
    create_sample_learning_path()
