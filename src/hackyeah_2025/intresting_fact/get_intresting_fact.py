import os
import random

# from langchain_aws.retrievers import AmazonKnowledgeBasesRetriever
# from langchain_openai import ChatOpenAI
# from generate_prompt import losowe_query_emerytury


# retriever = AmazonKnowledgeBasesRetriever(
#     knowledge_base_id="MUNG1PSGRA",
#     region_name="eu-central-1",
# )
# llm = ChatOpenAI(
#     model="gpt-4o-mini",   # albo "gpt-3.5-turbo"
#     temperature=0.2,
# )


facts = [
"Najwyższa wartość emerytury bez dodatków występuje w powiecie Gliwice i wynosi 48 673,53 zł (Rok 2024)",
"Średnia przeciętnej emerytury wynosi 3713.32 zł dla wszystkich powiatw (Rok 2024)",
"Najniższa wartość emerytury bez dodatków pielęgnacyjnych wynosi 0,02 zł i występuje w powiecie oleśnickim (Rok 2024)",
"Najwyzsza emerytura z bez dodatków pielęgnacyjnych wynosi dla kobiet 37874.5 (Rok 2024)",
"Najwyzsza emerytura z bez dodatków pielęgnacyjnych wynosi dla mezczyzn 48673.5 (Rok 2024)",
"Średnia przeciętna emerytura bez dodatków pielegnacyjnych po wszystkich powiatach wynosi 3045 dla kobiet i 4381 dla mężczyzn (Rok 2024)",
"Średnia przeciętna emerytura z dodatkami pielegnacyjnymi h po wszystkich powiatach wynosi 3129 dla kobiet i 4488 dla mężczyzn (Rok 2024)",
"Średnia emerytura bez dodatkw w powiecie Warszawskim wynosiła 4280 a w powiecie Krakowskim 4828 (Rok 2024)",
"Średnia emerytura z dodatkami pielegnacyjnymi w powiecie Warszawskim wynosiła 4954 a w powiecie Krakowskim 4405 (Rok 2024)",
]
def generate_intresting_fact():

    return random.choice(facts)

