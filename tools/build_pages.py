"""Gera o site de links em português e inglês a partir dos dados abaixo.

Páginas geradas:
  index.html            início: simulados por provedor, últimos artigos, podcast, autor e FAQ
  artigos/index.html    todos os artigos (cada card abre o artigo completo na AWS Community ou no Medium)
  podcast/index.html    podcast AWS em 5 Minutos, com Spotify e Deezer
  en/, en/articles/, en/podcast/   as mesmas páginas em inglês
  sitemap.xml

Para editar textos ou links: altere PROVIDERS, COURSES, ARTICLES ou TEXT e rode  python3 tools/build_pages.py
"""
import datetime
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://guilherme-benfica.github.io/links/"
VERSION = "21"  # aumente quando mudar style.css, site.js ou as imagens (evita cache antigo)

PROFILE = {
    "name": "Guilherme Benfica",
    "linkedin": "https://www.linkedin.com/in/guilherme-benfica/",
    "credly": "https://www.credly.com/users/guilherme-benfica/badges#credly",
    "builder": "https://builder.aws.com/community/@guilhermebenfica?tab=articles",
    "medium": "https://medium.com/@guilherme.benfica",
    "spotify": "https://open.spotify.com/show/0LcqbpbcZJSH9lY97S4NF5",
    "deezer": "https://www.deezer.com/show/1003821491",
}

# Caminho de cada página em cada idioma (relativo a SITE)
PAGES = {
    "home": {"pt": "", "en": "en/"},
    "articles": {"pt": "artigos/", "en": "en/articles/"},
    "podcast": {"pt": "podcast/", "en": "en/podcast/"},
}

# Imagem de compartilhamento (LinkedIn, WhatsApp). O nome muda (v4, v5...) quando a imagem muda,
# porque as redes guardam a imagem antiga em cache.
OG_IMAGE = {
    "home": {"pt": "og-bilingue-v5.jpg", "en": "og-en-v5.jpg"},
    "articles": {"pt": "og-artigos-v1.jpg", "en": "og-artigos-v1.jpg"},
    "podcast": {"pt": "og-podcast-v1.jpg", "en": "og-podcast-v1.jpg"},
}

# Google Search Console: cole aqui só o valor de "content" da tag HTML de verificação (vazio = sem tag)
GOOGLE_SITE_VERIFICATION = ""

# Cursos em vídeo (seção logo abaixo do topo da página inicial).
# "soon" mostra "Em breve" com o link do simulado do mesmo exame. Ao publicar: "status": "live" e "url" com o link da Udemy.
VIDEO = {"status": "live", "course": "clf", "length": "5h21",
         # aula de amostra tocada no site (capa como imagem inicial; legenda em português)
         "lesson": {"src": "media/aula-a-grade-do-curso.mp4", "vtt": "media/aula-a-grade-do-curso.vtt", "poster": "img/capa-curso-clf.webp"},
         "url": "https://www.udemy.com/course/curso-aws-cloud-practitioner/?referralCode=61F5CF0DAD5C7243453F"}

# Provedores, na ordem das abas. "soon" = aba "Em breve", sem cursos ainda.
# Para lançar um provedor: troque "status" para "live" e adicione os cursos dele em COURSES com "provider" igual ao "id".
PROVIDERS = [
    {"id": "aws", "name": "AWS", "status": "live", "tab_badge": "saa",
     "h3": {"pt": "Simulados AWS", "en": "AWS practice exams"},
     "blurb": {"pt": "Do Cloud Practitioner ao Security Specialty", "en": "From Cloud Practitioner to Security Specialty"}},
    {"id": "azure", "name": "Microsoft Azure", "status": "live", "tab_badge": "az900",
     "h3": {"pt": "Simulados Microsoft Azure", "en": "Microsoft Azure practice exams"},
     "blurb": {"pt": "Fundamentos de nuvem e de IA", "en": "Cloud and AI fundamentals"}},
    {"id": "gcp", "name": "Google Cloud", "status": "soon",
     "h3": {"pt": "Simulados do Google Cloud em breve", "en": "Google Cloud practice exams coming soon"}},
    {"id": "claude", "name": "Claude", "status": "soon",
     "h3": {"pt": "Simulados do Claude em breve", "en": "Claude practice exams coming soon"}},
]

# Ordem = jornada sugerida dentro de cada provedor.
# "q" = questões por simulado (são 5 simulados por curso).
# Curso que existe só em um idioma: deixe a chave do outro idioma fora de "url" (e de "coupon").
# Capas em img/{id}-pt.webp e img/{id}-en.webp (750x422) e selo em img/badge-{id}.webp (240x240).
COURSES = [
    {
        "id": "clf", "provider": "aws", "q": 65, "code": "CLF-C02", "name": "Cloud Practitioner", "full": "AWS Certified Cloud Practitioner",
        "level": {"pt": "Foundational", "en": "Foundational"},
        "tag": {"pt": "Ideal para começar", "en": "Best place to start"},
        "desc": {"pt": "Sua primeira certificação AWS: conceitos de nuvem, segurança, serviços principais, preços e suporte.",
                 "en": "Your first AWS certification: cloud concepts, security, core services, pricing, and support."},
        "coupon": {},  # AWSNOVFREE expirou em 03/12/2026
        "url": {"pt": "https://www.udemy.com/course/simulados-aws-cloud-practitioner-clf-c02-atualizado/?referralCode=EC24E96FDD556E35A0CD",
                "en": "https://www.udemy.com/course/aws-cloud-practitioner-practice-exams-clf-c02-updated/?referralCode=2849BD6DE0A1EBC83FCE"},
    },
    {
        "id": "aif", "provider": "aws", "q": 65, "code": "AIF-C01", "name": "AI Practitioner", "full": "AWS Certified AI Practitioner",
        "level": {"pt": "Foundational", "en": "Foundational"},
        "tag": {"pt": "Não exige programação", "en": "No coding required"},
        "desc": {"pt": "Fundamentos de IA e ML, IA generativa, agentes, Amazon Bedrock e IA responsável.",
                 "en": "AI and ML fundamentals, generative AI, agents, Amazon Bedrock, and responsible AI."},
        "coupon": {},  # AWSNOVFREE expirou em 03/12/2026
        "url": {"pt": "https://www.udemy.com/course/simulados-aws-ai-practitioner-aif-c01-atualizado/?referralCode=81BEE17F71273E8EC291",
                "en": "https://www.udemy.com/course/aws-ai-practitioner-practice-exams-aif-c01/?referralCode=43233F7D54E7BBA1B47E"},
    },
    {
        "id": "aib", "provider": "aws", "q": 65, "code": "AIB-C01", "name": "AI Business Strategist", "full": "AWS Certified AI Business Strategist",
        "level": {"pt": "Business", "en": "Business"},
        "tag": {"pt": "Para liderança e negócios", "en": "For business and leadership"},
        "desc": {"pt": "Estratégia de IA, valor para o negócio, governança e liderança de iniciativas de IA.",
                 "en": "AI strategy, business value, governance, and leading AI initiatives."},
        "coupon": {},  # AWSNOVFREE expirou em 03/12/2026
        "url": {"pt": "https://www.udemy.com/course/simulados-aws-ai-business-strategist-aib-c01/?referralCode=FE9480FFEC3ACC4BABCC",
                "en": "https://www.udemy.com/course/aws-ai-business-strategist-practice-exams-aib-c01/?referralCode=9FB0C7D2A84E522D44F3"},
    },
    {
        "id": "saa", "provider": "aws", "q": 65, "code": "SAA-C03", "name": "Solutions Architect", "full": "AWS Certified Solutions Architect - Associate",
        "level": {"pt": "Associate", "en": "Associate"},
        "tag": {"pt": "Atualizado para o SAA-C03", "en": "Updated for SAA-C03"},
        "desc": {"pt": "Arquiteturas seguras, resilientes, de alto desempenho e com custo otimizado na AWS.",
                 "en": "Secure, resilient, high-performing, and cost-optimized architectures on AWS."},
        "coupon": {},  # AWSNOVFREE expirou em 03/12/2026
        "url": {"pt": "https://www.udemy.com/course/simulados-aws-solutions-architect-associate-saa-c03/?referralCode=445FF407FA9693C075BF",
                "en": "https://www.udemy.com/course/aws-solutions-architect-associate-practice-exams-saa-c03/?referralCode=991CDCBF48F2343FEAE3"},
    },
    {
        "id": "dva", "provider": "aws", "q": 65, "code": "DVA-C03", "name": "Developer", "full": "AWS Certified Developer - Associate",
        "level": {"pt": "Associate", "en": "Associate"},
        "tag": {"pt": "Atualizado para o DVA-C03", "en": "Updated for DVA-C03"},
        "desc": {"pt": "Lambda, APIs, DynamoDB, CI/CD, segurança e IA para escrever e testar código na AWS.",
                 "en": "Lambda, APIs, DynamoDB, CI/CD, security, and AI to write and test code on AWS."},
        "coupon": {},  # cupom esgotou em 29/11/2026
        "url": {"en": "https://www.udemy.com/course/aws-developer-associate-dva-c03-practice-exam/?referralCode=F8219D0B43A9F71EDA7D"},
    },
    {
        "id": "soa", "provider": "aws", "q": 65, "code": "SOA-C03", "name": "CloudOps Engineer", "full": "AWS Certified CloudOps Engineer - Associate",
        "level": {"pt": "Associate", "en": "Associate"},
        "tag": {"pt": "Operações na nuvem", "en": "Cloud operations"},
        "desc": {"pt": "Monitoramento, confiabilidade, implantação, automação, segurança e redes na operação de workloads na AWS.",
                 "en": "Monitoring, reliability, deployment, automation, security, and networking for operating AWS workloads."},
        "coupon": {},  # AWSNOVFREE expirou em 03/12/2026
        "url": {"en": "https://www.udemy.com/course/aws-cloudops-engineer-associate-practice-exams-soa-c03/?referralCode=AFFFE1844667F67AFF31"},
    },
    {
        "id": "dea", "provider": "aws", "q": 65, "code": "DEA-C01", "name": "Data Engineer", "full": "AWS Certified Data Engineer - Associate",
        "level": {"pt": "Associate", "en": "Associate"},
        "tag": {"pt": "Engenharia de dados", "en": "Data engineering"},
        "desc": {"pt": "Ingestão e transformação de dados, armazenamento, operações, segurança e governança de dados.",
                 "en": "Data ingestion and transformation, storage, operations, security, and data governance."},
        "coupon": {},  # AWSNOVFREE expirou em 03/12/2026
        "url": {"en": "https://www.udemy.com/course/aws-data-engineer-associate-exams-dea-c01/?referralCode=2BD5187F8E064CA6F1E3"},
    },
    {
        "id": "mla", "provider": "aws", "q": 65, "code": "MLA-C02", "name": "Machine Learning Engineer", "full": "AWS Certified Machine Learning Engineer - Associate",
        "level": {"pt": "Associate", "en": "Associate"},
        "tag": {"pt": "Atualizado para o MLA-C02", "en": "Updated for MLA-C02"},
        "desc": {"pt": "Preparação de dados, modelos, implantação, MLOps e IA generativa com SageMaker AI e Amazon Bedrock.",
                 "en": "Data preparation, models, deployment, MLOps, and generative AI with SageMaker AI and Amazon Bedrock."},
        "coupon": {},  # AWSNOVFREE expirou em 03/12/2026
        "url": {"pt": "https://www.udemy.com/course/simulados-aws-machine-learning-engineer-mla-c02/?referralCode=425ACC388C26A359F7CD",
                "en": "https://www.udemy.com/course/aws-machine-learning-engineer-practice-exams-mla-c02/?referralCode=CFB4C2B61A3481D5FB71"},
    },
    {
        "id": "aip", "provider": "aws", "q": 75, "code": "AIP-C01", "name": "Generative AI Developer", "full": "AWS Certified Generative AI Developer - Professional",
        "level": {"pt": "Professional", "en": "Professional"},
        "tag": {"pt": "IA generativa para desenvolvedores", "en": "Generative AI for developers"},
        "desc": {"pt": "Soluções de IA generativa em produção: modelos de fundação, RAG, agentes, segurança e governança.",
                 "en": "Generative AI solutions in production: foundation models, RAG, agents, security, and governance."},
        "coupon": {},  # AWSNOVFREE expirou em 03/12/2026
        "url": {"en": "https://www.udemy.com/course/aws-generative-ai-developer-pro-aip-c01-practice-exams/?referralCode=03F62D6B6133E1972CB5"},
    },
    {
        "id": "sap", "provider": "aws", "q": 75, "code": "SAP-C03", "name": "Solutions Architect Professional", "full": "AWS Certified Solutions Architect - Professional",
        "level": {"pt": "Professional", "en": "Professional"},
        "tag": {"pt": "Atualizado para o SAP-C03", "en": "Updated for SAP-C03"},
        "desc": {"pt": "Arquitetura em várias contas e regiões, IA generativa, segurança, custo, resiliência e migração.",
                 "en": "Multi-account and multi-Region architecture, generative AI, security, cost, resilience, and migration."},
        "coupon": {},  # cupom esgotou em 29/11/2026
        "url": {"en": "https://www.udemy.com/course/aws-solutions-architect-professional-sap-c03-practice-exam/?referralCode=771289752856D1C25004"},
    },
    {
        "id": "dop", "provider": "aws", "q": 75, "code": "DOP-C02", "name": "DevOps Engineer", "full": "AWS Certified DevOps Engineer - Professional",
        "level": {"pt": "Professional", "en": "Professional"},
        "tag": {"pt": "CI/CD e automação", "en": "CI/CD and automation"},
        "desc": {"pt": "CI/CD, infraestrutura como código, monitoramento, resposta a incidentes e resiliência na AWS.",
                 "en": "CI/CD, infrastructure as code, monitoring, incident response, and resilience on AWS."},
        "coupon": {},  # AWSNOVFREE expirou em 03/12/2026
        "url": {"en": "https://www.udemy.com/course/aws-devops-engineer-professional-dop-c02-exams/?referralCode=F68032583C901E6C8C48"},
    },
    {
        "id": "scs", "provider": "aws", "q": 65, "code": "SCS-C03", "name": "Security Specialty", "full": "AWS Certified Security - Specialty",
        "level": {"pt": "Specialty", "en": "Specialty"},
        "tag": {"pt": "Segurança na AWS", "en": "Security on AWS"},
        "desc": {"pt": "IAM, KMS, proteção de dados, segurança de infraestrutura, detecção e resposta a incidentes.",
                 "en": "IAM, KMS, data protection, infrastructure security, detection, and incident response."},
        "coupon": {},  # AWSNOVFREE expirou em 03/12/2026
        "url": {"pt": "https://www.udemy.com/course/simulados-aws-certified-security-specialty-scs-c03/?referralCode=006C4B60F96E8D9670BB",
                "en": "https://www.udemy.com/course/aws-certified-security-specialty-scs-c03-exams/?referralCode=FB0A269DE5DE45278800"},
    },
    {
        "id": "az900", "provider": "azure", "q": 50, "code": "AZ-900", "name": "Azure Fundamentals", "full": "Microsoft Certified: Azure Fundamentals",
        "level": {"pt": "Fundamentals", "en": "Fundamentals"},
        "tag": {"pt": "Ideal para começar no Azure", "en": "Best place to start on Azure"},
        "desc": {"pt": "Conceitos de nuvem, arquitetura e serviços do Azure, gerenciamento e governança.",
                 "en": "Cloud concepts, Azure architecture and services, management, and governance."},
        "coupon": {},
        "url": {"pt": "https://www.udemy.com/course/simulados-microsoft-azure-fundamentals-az-900-completo/?referralCode=FA63BD19245FC3DE59F2",
                "en": "https://www.udemy.com/course/microsoft-azure-az-900-fundamentals-practice-exams/?referralCode=63B164851968EDC5ACCF"},
    },
    {
        "id": "ai901", "provider": "azure", "q": 50, "code": "AI-901", "name": "Azure AI Fundamentals", "full": "Microsoft Certified: Azure AI Fundamentals",
        "level": {"pt": "Fundamentals", "en": "Fundamentals"},
        "tag": {"pt": "Não exige experiência com IA", "en": "No AI experience required"},
        "desc": {"pt": "Conceitos de IA, IA generativa e agentes, e soluções de IA com o Microsoft Foundry.",
                 "en": "AI concepts, generative AI and agents, and AI solutions with Microsoft Foundry."},
        "coupon": {},
        "url": {"pt": "https://www.udemy.com/course/simulados-microsoft-azure-ai-fundamentals-ai-901-completo/?referralCode=69287CCC70889FB1933F",
                "en": "https://www.udemy.com/course/microsoft-azure-ai-fundamentals-practice-exams-ai-901/?referralCode=732282EB5C7012969BC8"},
    },
]

# Artigos, do mais novo para o mais antigo. "platform": builder (AWS Community) ou medium.
# "lang" = idioma do artigo. "topic" define o ícone e a cor do card: ai, agents, hands, cert, azure.
# "cover" = capa do artigo em img/ (960x540, sem foto pessoal); sem "cover", o card mostra o ícone do tema.
# O primeiro da lista aparece em destaque na página de artigos.
PLATFORMS = {
    "builder": {"name": "AWS Community", "read": {"pt": "Ler na AWS Community", "en": "Read on AWS Community"}},
    "medium": {"name": "Medium", "read": {"pt": "Ler no Medium", "en": "Read on Medium"}},
}
ARTICLES = [
    {
        "id": "ergo", "platform": "builder", "lang": "en", "topic": "ai", "cover": "art-ergo.webp",
        "title": "Amazon Ergo vs Claude, GPT, Gemini and Kimi: what the numbers really say",
        "tag": {"pt": "IA generativa", "en": "Generative AI"},
        "summary": {"pt": "Análise com fontes do Amazon Ergo: velocidade, preço no Amazon Bedrock, benchmarks contra Claude, GPT, Gemini e Kimi, como chamar o modelo e a licença.",
                    "en": "A sourced look at Amazon Ergo: speed, Amazon Bedrock pricing, benchmarks against Claude, GPT, Gemini, and Kimi, how to call it, and the license."},
        "url": "https://builder.aws.com/content/3MwARZ18VYTO0Gr7YCdkxMjBG1U/amazon-ergo-vs-claude-gpt-gemini-and-kimi-what-the-numbers-really-say",
    },
    {
        "id": "study", "platform": "builder", "lang": "en", "topic": "cert", "cover": "art-study.webp",
        "title": "AWS Certifications 2026–2027: A Study Method and Free Practice Exams",
        "tag": {"pt": "Certificações", "en": "Certifications"},
        "summary": {"pt": "O que mudou nas certificações AWS em 2026, o que vem em 2027, um método simples de estudo com simulados e dicas que pouca gente usa.",
                    "en": "What changed in AWS certifications in 2026, what is coming in 2027, a simple study method with practice exams, and tips few people use."},
        "url": "https://builder.aws.com/content/3MYTBjCADfOlbETahZpdt7guTLN/aws-certifications-2026-2027-a-study-method-and-free-practice-exams",
    },
    {
        "id": "emulator", "platform": "builder", "lang": "en", "topic": "hands", "cover": "art-emulator.webp",
        "title": "AWS Emulator in practice: test AWS on your machine, with no account and no cost",
        "tag": {"pt": "Mão na massa", "en": "Hands-on"},
        "summary": {"pt": "Passo a passo para instalar o AWS Emulator, apontar a AWS CLI e um app Python para ele, criar recursos de S3 e DynamoDB, testar com pytest e rodar no GitHub Actions.",
                    "en": "Step by step: install AWS Emulator, point the AWS CLI and a Python app at it, create S3 and DynamoDB resources, test with pytest, and run it in GitHub Actions."},
        "url": "https://builder.aws.com/content/3M3qSo4KH3KNMJdJ6SExYVuylnA/aws-emulator-in-practice-test-aws-on-your-machine-with-no-account-and-no-cost",
    },
    {
        "id": "mcp", "platform": "medium", "lang": "pt", "topic": "azure", "cover": "art-mcp.webp",
        "title": "Agentes de IA com MCP, .NET e Azure",
        "tag": {"pt": "Azure · .NET", "en": "Azure · .NET"},
        "summary": {"pt": "Como expor regras de negócio como ferramentas para agentes de IA com o SDK oficial do MCP para C#, publicar no Azure Container Apps e consumir com um agente .NET e o Azure OpenAI.",
                    "en": "How to expose business rules as tools for AI agents with the official MCP C# SDK, host them on Azure Container Apps, and call them from a .NET agent with Azure OpenAI."},
        "url": "https://medium.com/@guilherme.benfica/agentes-de-ia-com-mcp-net-e-azure-a4c415f483be",
    },
    {
        "id": "wa-agent", "platform": "builder", "lang": "en", "topic": "agents", "cover": "art-wa-agent.webp",
        "title": "AWS Well-Architected Agent: Your Next Architecture Review Is an AI Agent (Hands-On Guide)",
        "tag": {"pt": "Agentes de IA", "en": "AI agents"},
        "summary": {"pt": "O que faz o AWS Well-Architected Agent, em prévia, que revisa contas e código de Terraform, CloudFormation e CDK, e como configurá-lo pela CLI para revisar antes do deploy.",
                    "en": "What the AWS Well-Architected Agent preview does, reviewing accounts and Terraform, CloudFormation, and CDK code, and how to set it up with the CLI to review before you deploy."},
        "url": "https://builder.aws.com/content/3L9VEo5WiXjgSS4VCus0g8SjBXJ/aws-well-architected-agent-your-next-architecture-review-is-an-ai-agent-hands-on-guide",
    },
    {
        "id": "first-cert", "platform": "builder", "lang": "en", "topic": "cert", "cover": "art-first-cert.webp",
        "title": "Which AWS Certification Should You Take First? CLF-C02, AIF-C01, AIB-C01 or MLA-C02",
        "tag": {"pt": "Certificações", "en": "Certifications"},
        "summary": {"pt": "Compara quatro portas de entrada na AWS e o que cada prova cobra, para você escolher a primeira certificação pelo seu objetivo e pela sua experiência.",
                    "en": "Compares four AWS entry points and what each exam actually tests, so you can pick your first certification by goal and experience."},
        "url": "https://builder.aws.com/content/3KtIdt14MsmiVS2TASQkIYxLCn6/which-aws-certification-should-you-take-first-clf-c02-aif-c01-aib-c01-or-mla-c02",
    },
]
HOME_ARTICLES = ["ergo", "mcp", "emulator", "study", "wa-agent", "first-cert"]  # ordem do carrossel da página inicial

TEXT = {
    "pt": {
        "html_lang": "pt-BR", "og_locale": "pt_BR",
        "lang_label": "Idioma", "lang_pt": "Português", "lang_en": "English",
        "nav_label": "Seções do site",
        "nav": {"simulados": "Simulados", "articles": "Artigos", "podcast": "Podcast"},
        "skip": "Pular para o conteúdo",
        "hint": "This page is also available in English.", "hint_link": "View in English", "hint_close": "Fechar",
        "disclaimer": "Cursos independentes, sem afiliação com a Amazon Web Services nem com a Microsoft. AWS, Microsoft Azure, Spotify, Deezer e os nomes das certificações são marcas de seus respectivos donos.",
        "footer_links": [("linkedin", "LinkedIn"), ("builder", "AWS Community"), ("medium", "Medium"), ("spotify", "Spotify"), ("deezer", "Deezer"), ("credly", "Credly")],
        "listen": {"spotify": ("Ouvir no", "Ouvir o podcast AWS em 5 Minutos no Spotify"), "deezer": ("Ouvir na", "Ouvir o podcast AWS em 5 Minutos na Deezer")},
        "photo_alt": "Foto de Guilherme Benfica",
        "pod_alt": "Capa do podcast AWS em 5 Minutos",
        "art_lang": {"pt": "Em português", "en": "Em inglês"},
        "art_aria": "{title}: abre o artigo completo no site {platform}",
        "home": {
            "title": "Simulados AWS e Microsoft Azure | AZ-900, AI-901, SAA-C03, SAP-C03 e mais",
            "description": "Simulados com todas as respostas comentadas para {n} certificações AWS e Microsoft Azure (AZ-900, AI-901, CLF-C02, SAA-C03, SAP-C03 e mais) e cursos em vídeo. Feitos por quem tem 37 certificações em nuvem.",
            "eyebrow": "AWS Golden Jacket · Azure Solutions Architect Expert",
            "h1": "Simulados e cursos em vídeo para certificações de <em>nuvem&nbsp;e&nbsp;IA</em>",
            "lede": "Simulados escritos a partir do guia oficial de cada exame, no formato e no tempo da prova, com todas as respostas comentadas. E cursos em vídeo, com aulas passo a passo.",
            "cta": "Escolher meu simulado",
            "stat_labels": ("certificações cobertas", "simulados completos", "questões comentadas"), "thousands": ".",
            "vid_kicker": "Cursos em vídeo", "vid_soon": "Em breve", "vid_new": "Novo",
            "vid_h2": "Aulas passo a passo, em português",
            "vid_p": "O primeiro é o AWS Cloud Practitioner (CLF-C02), para quem está começando na nuvem: conceitos, segurança, serviços principais, preços e suporte, explicados do zero.",
            "vid_btn_exam": "Ver o simulado do {code}", "vid_follow": "Seguir no LinkedIn", "vid_btn_live": "Começar o curso",
            "vid_kicker_live": "Curso em vídeo", "vid_h2_live": "Do zero à sua primeira certificação AWS",
            "vid_facts": ("5h21 de aulas", "Teste em cada seção", "Simulado final de 65 questões"),
            "vid_p_live": "O curso completo do AWS Cloud Practitioner (CLF-C02), ensinado por um AWS Golden Jacket. Direto ao ponto, construído sobre o guia oficial do exame e pensado para quem está começando.",
            "vid_note": "Aula grátis: A grade do curso · 2\u00a0min", "vid_play": "Assistir à aula A grade do curso", "vid_aria": "Aula A grade do curso, do curso AWS Cloud Practitioner",
            "courses_kicker": "Simulados na Udemy",
            "courses_h2": "Escolha sua certificação",
            "tabs_label": "Escolha o provedor de nuvem",
            "soon": "Em breve",
            "count": ("{n} certificação", "{n} certificações"),
            "soon_p": "Estou preparando os próximos simulados. Siga no LinkedIn para saber quando lançar.",
            "soon_btn": "Seguir no LinkedIn",
            "courses_note": "Os cursos com botão PT / EN têm versão nos dois idiomas. Os demais estão em inglês.",
            "course_lang_label": "Idioma do simulado",
            "btn_by_lang": {"pt": "Ver simulado na Udemy", "en": "Ver na Udemy (em inglês)"},
            "aria_by_lang": {"pt": "Abrir o simulado {code} {name} em português na Udemy", "en": "Abrir o simulado {code} {name} em inglês na Udemy"},
            "meta": "5 simulados · {q} questões cada", "meta_only": {"en": " · em inglês"},
            "benefits_h2": "O que você encontra em cada simulado",
            "benefits": [
                ("Todas as alternativas explicadas", "Por que a certa está certa e por que cada uma das outras está errada."),
                ("Um exemplo prático por questão", "Cada explicação traz um cenário real para fixar o conceito."),
                ("No ritmo da prova", "Simulados cronometrados, com o número de questões do exame."),
                ("Guiado pelo exame oficial", "Domínios e pesos do guia oficial de cada certificação."),
            ],
            "arts_kicker": "Artigos",
            "arts_h2": "Últimos artigos",
            "arts_more": "Ver todos os artigos",
            "car_label": "Artigos: role para o lado para ver mais",
            "car_prev": "Artigos anteriores", "car_next": "Próximos artigos",
            "pod_kicker": "Podcast grátis",
            "pod_p": "Um serviço da AWS por episódio, em cerca de 5 minutos: o que é, como funciona, quando usar, quando não usar e o erro mais comum. Para estudar no trânsito, na academia ou antes da prova.",
            "author_kicker": "Quem escreveu",
            "author_h2": "Feito por quem tem 37 certificações em nuvem",
            "author_p": "Sou Guilherme Benfica, engenheiro de software sênior com 37 certificações em nuvem: sou AWS Golden Jacket, com todas as certificações AWS ativas, e Azure Solutions Architect Expert. Cada prova exigiu meses de preparação, e foi assim que aprendi o que realmente decide a aprovação: interpretar o cenário, e não decorar respostas. Esses simulados reúnem essa experiência.",
            "author_links": [("linkedin", "Conectar no LinkedIn"), ("builder", "Artigos na AWS Community"), ("medium", "Artigos no Medium"), ("credly", "Certificações no Credly")],
            "faq_h2": "Perguntas frequentes",
            "lang_all": "Sim. Todos os cursos têm uma versão em português e outra em inglês, com as mesmas questões e explicações. É só escolher PT ou EN no card.",
            "lang_some": "Depende do curso. {both} têm uma versão em português e outra em inglês, com as mesmas questões e explicações: é só escolher PT ou EN no card. {only} estão disponíveis em inglês.",
            "and": " e ",
            "video_soon": "Sim. O primeiro é o AWS Cloud Practitioner (CLF-C02), em português, com aulas passo a passo para quem está começando. Quando ele for publicado, o link aparece aqui no site.",
            "video_live": "Sim. O primeiro é o AWS Cloud Practitioner (CLF-C02), em português, com aulas passo a passo para quem está começando. O link está na seção Cursos em vídeo, no topo da página.",
            "faq": [
                ("Os simulados são em português?", "{lang_answer}"),
                ("Qual simulado devo fazer primeiro?", "Comece pelo seu objetivo. Na AWS: nuvem em geral (CLF-C02), IA sem programação (AIF-C01 e AIB-C01), arquitetura (SAA-C03 e depois SAP-C03), desenvolvimento (DVA-C03), operações (SOA-C03), DevOps (DOP-C02), dados (DEA-C01), machine learning (MLA-C02), IA generativa para desenvolvedores (AIP-C01) ou segurança (SCS-C03). No Azure: fundamentos de nuvem (AZ-900) ou fundamentos de IA (AI-901). Quem está começando pode partir do CLF-C02 ou do AZ-900."),
                ("As questões são as mesmas da prova real?", "Não. São questões originais, escritas a partir do guia oficial de cada exame para treinar o mesmo tipo de raciocínio que a prova cobra."),
                ("Preciso saber programar?", "Para o CLF-C02, o AIF-C01, o AIB-C01 e o AZ-900, não. O AI-901 é de fundamentos, mas cobra o uso do Microsoft Foundry, então ajuda conhecer o básico de Python. Os demais cursos AWS são de nível Associate, Professional ou Specialty e esperam experiência prática: o DVA-C03 e o DOP-C02 pedem familiaridade com desenvolvimento e automação, o DEA-C01 com pipelines de dados, e o MLA-C02 e o AIP-C01 com machine learning e desenvolvimento de IA."),
                ("O link do card já aplica o cupom?", "Quando há cupom ativo, sim: o link do card já leva o cupom. Cupons da Udemy têm prazo e limite de usos, então, se o preço aparecer cheio, o cupom expirou ou aquele curso está sem cupom no momento."),
                ("Por quanto tempo tenho acesso?", "Na Udemy, o acesso ao curso é vitalício e inclui as atualizações dos simulados."),
                ("Vai ter curso em vídeo?", "{video_answer}"),
                ("Vai ter simulado de Google Cloud e do Claude?", "Sim, estão a caminho. Siga no LinkedIn para saber quando lançarem."),
            ],
            "img_alt": "Capa do curso de simulados {full} ({code})",
            "list_name": "Simulados de certificação de Guilherme Benfica",
        },
        "articles": {
            "title": "Artigos sobre AWS, Azure e IA | Guilherme Benfica",
            "description": "Guias práticos e análises sobre AWS, Microsoft Azure, IA generativa, agentes e certificações. Leia os artigos completos na AWS Community e no Medium.",
            "kicker": "Artigos",
            "h1": "Artigos técnicos sobre nuvem e IA",
            "lede": "Guias práticos e análises sobre AWS, Azure, IA generativa, agentes e certificações. Cada card leva ao artigo completo na AWS Community ou no Medium.",
            "follow": [("builder", "Seguir na AWS Community"), ("medium", "Seguir no Medium")],
            "list_h2": "Todos os artigos",
            "cta_h2": "Vai tirar uma certificação?",
            "cta_p": "Treine com simulados no formato da prova, com todas as respostas comentadas.",
            "cta_btn": "Ver os simulados",
        },
        "podcast": {
            "title": "AWS em 5 Minutos | Podcast grátis no Spotify e na Deezer",
            "description": "Um serviço da AWS por episódio, em cerca de 5 minutos e em português: o que é, como funciona, quando usar, quando não usar e o erro mais comum. Grátis no Spotify e na Deezer.",
            "kicker": "Podcast grátis · em português",
            "lede": "Um serviço da AWS por episódio, em cerca de 5 minutos. Para estudar no trânsito, na academia ou antes da prova.",
            "format_h2": "Como é cada episódio",
            "format": ["O que é", "Como funciona", "Quando usar", "Quando não usar", "O erro mais comum"],
            "cta_h2": "Quer testar o que aprendeu?",
            "cta_p": "Os simulados treinam o mesmo raciocínio que a prova cobra, com todas as respostas comentadas.",
            "cta_btn": "Ver os simulados",
        },
    },
    "en": {
        "html_lang": "en", "og_locale": "en_US",
        "lang_label": "Language", "lang_pt": "Português", "lang_en": "English",
        "nav_label": "Site sections",
        "nav": {"simulados": "Practice exams", "articles": "Articles", "podcast": "Podcast"},
        "skip": "Skip to content",
        "hint": "Esta página também está disponível em português.", "hint_link": "Ver em português", "hint_close": "Close",
        "disclaimer": "Independent courses, not affiliated with Amazon Web Services or Microsoft. AWS, Microsoft Azure, Spotify, Deezer, and the certification names are trademarks of their respective owners.",
        "footer_links": [("linkedin", "LinkedIn"), ("builder", "AWS Community"), ("medium", "Medium"), ("spotify", "Spotify"), ("deezer", "Deezer"), ("credly", "Credly")],
        "listen": {"spotify": ("Listen on", "Listen to the AWS em 5 Minutos podcast on Spotify"), "deezer": ("Listen on", "Listen to the AWS em 5 Minutos podcast on Deezer")},
        "photo_alt": "Photo of Guilherme Benfica",
        "pod_alt": "Cover of the AWS em 5 Minutos podcast",
        "art_lang": {"pt": "In Portuguese", "en": "In English"},
        "art_aria": "{title}: opens the full article on {platform}",
        "home": {
            "title": "AWS and Microsoft Azure Practice Exams | AZ-900, AI-901, SAA-C03, SAP-C03 and more",
            "description": "Practice exams with every answer explained for {n} AWS and Microsoft Azure certifications (AZ-900, AI-901, CLF-C02, SAA-C03, SAP-C03, and more), plus video courses. Built by someone with 37 cloud certifications.",
            "eyebrow": "AWS Golden Jacket · Azure Solutions Architect Expert",
            "h1": "Practice exams and video courses for <em>cloud and AI</em> certifications",
            "lede": "Practice exams written from each official exam guide, in the real exam's format and timing, with every answer explained. Plus video courses with step-by-step lessons.",
            "cta": "Choose my practice exam",
            "stat_labels": ("certifications covered", "full practice exams", "explained questions"), "thousands": ",",
            "vid_kicker": "Video courses", "vid_soon": "Coming soon", "vid_new": "New",
            "vid_h2": "Step-by-step lessons, in Portuguese",
            "vid_p": "The first one is AWS Cloud Practitioner (CLF-C02), for anyone starting out in the cloud: concepts, security, core services, pricing, and support, explained from scratch.",
            "vid_btn_exam": "See the {code} practice exams", "vid_follow": "Follow on LinkedIn", "vid_btn_live": "Start the course",
            "vid_kicker_live": "Video course · in Portuguese", "vid_h2_live": "From zero to your first AWS certification",
            "vid_facts": ("5h 21min of lessons", "A quiz in every section", "Final 65-question practice exam"),
            "vid_p_live": "The complete AWS Cloud Practitioner (CLF-C02) course, in Portuguese, taught by an AWS Golden Jacket. Straight to the point, built on the official exam guide, and designed for cloud beginners.",
            "vid_note": "Free lesson (in Portuguese): the course roadmap · 2\u00a0min", "vid_play": "Play the course roadmap lesson", "vid_aria": "Lesson from the AWS Cloud Practitioner course, in Portuguese: the course roadmap",
            "courses_kicker": "Practice exams on Udemy",
            "courses_h2": "Choose your certification",
            "tabs_label": "Choose the cloud provider",
            "soon": "Coming soon",
            "count": ("{n} certification", "{n} certifications"),
            "soon_p": "I'm preparing the next practice exams. Follow me on LinkedIn to know when they launch.",
            "soon_btn": "Follow on LinkedIn",
            "courses_note": "Courses with a PT / EN switch come in both languages. The others are in English.",
            "course_lang_label": "Practice exam language",
            "btn_by_lang": {"en": "View practice exams on Udemy", "pt": "View on Udemy (Portuguese)"},
            "aria_by_lang": {"en": "Open the {code} {name} practice exams in English on Udemy", "pt": "Open the {code} {name} practice exams in Portuguese on Udemy"},
            "meta": "5 exams · {q} questions each", "meta_only": {"pt": " · in Portuguese"},
            "benefits_h2": "What you get in every practice exam",
            "benefits": [
                ("Every option explained", "Why the right answer is right and why each of the others is wrong."),
                ("A practical example per question", "Each explanation includes a real scenario to lock in the concept."),
                ("At the real exam's pace", "Timed exams with the same number of questions as the real test."),
                ("Built on the official exam", "Domains and weights from each certification's official guide."),
            ],
            "arts_kicker": "Articles",
            "arts_h2": "Latest articles",
            "arts_more": "See all articles",
            "car_label": "Articles: scroll sideways to see more",
            "car_prev": "Previous articles", "car_next": "Next articles",
            "pod_kicker": "Free podcast · in Portuguese",
            "pod_p": "One AWS service per episode, in about 5 minutes: what it is, how it works, when to use it, when not to, and the most common mistake. Study on your commute, at the gym, or right before the exam.",
            "author_kicker": "Who wrote them",
            "author_h2": "Built by someone with 37 cloud certifications",
            "author_p": "I'm Guilherme Benfica, a senior software engineer with 37 cloud certifications: an AWS Golden Jacket, holding every active AWS certification, and an Azure Solutions Architect Expert. Each exam took months of preparation, and that taught me what really decides the exam: reading the scenario, not memorizing answers. These practice exams bring that experience together.",
            "author_links": [("linkedin", "Connect on LinkedIn"), ("builder", "Articles on AWS Community"), ("medium", "Articles on Medium"), ("credly", "Certifications on Credly")],
            "faq_h2": "Frequently asked questions",
            "lang_all": "Yes. Every course has an English and a Portuguese version, with the same questions and explanations. Just pick PT or EN on the card.",
            "lang_some": "It depends on the course. {both} come in English and Portuguese, with the same questions and explanations: just pick PT or EN on the card. {only} are available in English.",
            "and": ", and ",
            "video_soon": "Yes. The first one is AWS Cloud Practitioner (CLF-C02), in Portuguese, with step-by-step lessons for beginners. When it launches, the link will show up here.",
            "video_live": "Yes. The first one is AWS Cloud Practitioner (CLF-C02), in Portuguese, with step-by-step lessons for beginners. The link is in the Video courses section at the top of the page.",
            "faq": [
                ("Are the practice exams available in Portuguese?", "{lang_answer}"),
                ("Which practice exam should I take first?", "Start from your goal. On AWS: general cloud (CLF-C02), AI without coding (AIF-C01 and AIB-C01), architecture (SAA-C03, then SAP-C03), development (DVA-C03), operations (SOA-C03), DevOps (DOP-C02), data (DEA-C01), machine learning (MLA-C02), generative AI for developers (AIP-C01), or security (SCS-C03). On Azure: cloud fundamentals (AZ-900) or AI fundamentals (AI-901). If you are just starting, CLF-C02 or AZ-900 is a good first step."),
                ("Are these the real exam questions?", "No. They are original questions written from each official exam guide, to train the same kind of reasoning the exam tests."),
                ("Do I need to know how to code?", "Not for CLF-C02, AIF-C01, AIB-C01, or AZ-900. AI-901 is a fundamentals exam, but it covers using Microsoft Foundry, so basic Python helps. The other AWS courses are Associate, Professional, or Specialty level and expect hands-on experience: DVA-C03 and DOP-C02 expect familiarity with development and automation, DEA-C01 with data pipelines, and MLA-C02 and AIP-C01 with machine learning and AI development."),
                ("Does the card link already apply the coupon?", "When a coupon is active, yes: the card link already carries it. Udemy coupons have an expiry date and a limited number of uses, so if the full price shows up, the coupon has expired or that course has no coupon right now."),
                ("How long do I have access?", "On Udemy, course access is lifetime and includes updates to the practice exams."),
                ("Will there be video courses?", "{video_answer}"),
                ("Will there be Google Cloud and Claude practice exams?", "Yes, they are on the way. Follow me on LinkedIn to know when they launch."),
            ],
            "img_alt": "Course cover for the {full} ({code}) practice exams",
            "list_name": "Certification practice exams by Guilherme Benfica",
        },
        "articles": {
            "title": "Articles on AWS, Azure, and AI | Guilherme Benfica",
            "description": "Hands-on guides and analysis on AWS, Microsoft Azure, generative AI, agents, and certifications. Read the full articles on AWS Community and Medium.",
            "kicker": "Articles",
            "h1": "Technical articles on cloud and AI",
            "lede": "Hands-on guides and analysis on AWS, Azure, generative AI, agents, and certifications. Each card takes you to the full article on AWS Community or Medium.",
            "follow": [("builder", "Follow on AWS Community"), ("medium", "Follow on Medium")],
            "list_h2": "All articles",
            "cta_h2": "Preparing for a certification?",
            "cta_p": "Practice with exams in the real format, with every answer explained.",
            "cta_btn": "See the practice exams",
        },
        "podcast": {
            "title": "AWS em 5 Minutos | Free podcast on Spotify and Deezer",
            "description": "One AWS service per episode, in about 5 minutes and in Portuguese: what it is, how it works, when to use it, when not to, and the most common mistake. Free on Spotify and Deezer.",
            "kicker": "Free podcast · in Portuguese",
            "lede": "One AWS service per episode, in about 5 minutes. Study on your commute, at the gym, or right before the exam.",
            "format_h2": "What each episode covers",
            "format": ["What it is", "How it works", "When to use it", "When not to use it", "The most common mistake"],
            "cta_h2": "Want to test what you learned?",
            "cta_p": "The practice exams train the same reasoning the exam tests, with every answer explained.",
            "cta_btn": "See the practice exams",
        },
    },
}

ICONS = [
    '<path d="M9 12l2 2 4-4"/><circle cx="12" cy="12" r="9"/>',
    '<path d="M9 18h6"/><path d="M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
    '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2.5"/><path d="M9 2h6"/>',
    '<path d="M4 4h16v16H4z"/><path d="M4 9h16"/><path d="M9 9v11"/>',
]

LINK_ICONS = {
    "linkedin": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/>',
    "builder": '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5"/><path d="M9 13h7"/><path d="M9 17h5"/>',
    "medium": '<path d="M4 5h16v14H4z"/><path d="M8 9h8"/><path d="M8 12h8"/><path d="M8 15h5"/>',
    "credly": '<circle cx="12" cy="9" r="6"/><path d="M8.5 14l-1.5 7 5-3 5 3-1.5-7"/>',
}

# Ícone e cor de cada tema de artigo (desenho próprio, sem logo de empresa)
TOPIC_ICONS = {
    "ai": '<path d="M12 3l1.8 4.7 4.7 1.8-4.7 1.8L12 16l-1.8-4.7-4.7-1.8 4.7-1.8z"/><path d="M18.5 14.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z"/>',
    "agents": '<rect x="5" y="8" width="14" height="11" rx="3"/><path d="M12 8V5"/><circle cx="12" cy="4" r="1"/><circle cx="9.5" cy="13" r="1"/><circle cx="14.5" cy="13" r="1"/><path d="M9.5 16.2h5"/>',
    "hands": '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M7 9l3 3-3 3"/><path d="M12.5 15H17"/>',
    "cert": '<circle cx="12" cy="9" r="6"/><path d="M8.5 14l-1.5 7 5-3 5 3-1.5-7"/>',
    "azure": '<path d="M7 18h10a4 4 0 0 0 .6-7.95A6 6 0 0 0 6.2 9.2 4.4 4.4 0 0 0 7 18z"/><path d="M10.5 12.3l-1.6 1.7 1.6 1.7"/><path d="M13.5 12.3l1.6 1.7-1.6 1.7"/>',
}

ARROW_OUT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7"/><path d="M8 7h9v9"/></svg>'
ARROW_RIGHT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"/><path d="M13 6l6 6-6 6"/></svg>'
ARROW_LEFT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5"/><path d="M11 6l-6 6 6 6"/></svg>'
ARROW_DOWN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14"/><path d="M6 13l6 6 6-6"/></svg>'

e = html.escape

# Bandeiras do seletor de idioma (SVG próprio: o Windows não mostra emoji de bandeira)
_US_STRIPES = "".join(f'<rect y="{i * 14 / 13:.3f}" width="21" height="{14 / 13:.3f}" fill="#fff"/>' for i in range(1, 13, 2))
_US_STARS = "".join(f'<circle cx="{1.2 + 1.5 * x + (0.75 if y % 2 else 0):.2f}" cy="{1.1 + 1.25 * y:.2f}" r=".38" fill="#fff"/>'
                    for y in range(5) for x in range(5 if y % 2 == 0 else 4))
FLAGS = {
    "pt": '<svg class="flag" viewBox="0 0 21 14" aria-hidden="true"><rect width="21" height="14" fill="#009c3b"/>'
          '<path d="M1.8 7 10.5 1.3 19.2 7 10.5 12.7z" fill="#ffdf00"/><circle cx="10.5" cy="7" r="3.5" fill="#002776"/>'
          '<path d="M7.1 6.3c2.2-.4 4.8.1 6.8 1.3" stroke="#fff" stroke-width=".7" fill="none"/></svg>',
    "en": f'<svg class="flag" viewBox="0 0 21 14" aria-hidden="true"><rect width="21" height="14" fill="#b22234"/>{_US_STRIPES}'
          f'<rect width="8.4" height="{7 * 14 / 13:.3f}" fill="#3c3b6e"/>{_US_STARS}</svg>',
}


# ---------- utilidades ----------

def prefix(path):
    """Caminho relativo da página até a raiz do site ('' na raiz, '../' um nível abaixo...)."""
    return "../" * path.count("/")


def rel(from_path, to_path):
    """Link relativo de uma página para outra."""
    if from_path == to_path:
        return "./"
    return prefix(from_path) + to_path or "./"


def live_courses():
    live = {pr["id"] for pr in PROVIDERS if pr["status"] == "live"}
    return [c for c in COURSES if c["provider"] in live]


def course_link(c, lang):
    """Link da Udemy com o código de indicação e, se houver, o cupom gratuito."""
    url = c["url"][lang]
    code = c.get("coupon", {}).get(lang)
    if not code:
        return url
    return f"{url}{'&' if '?' in url else '?'}couponCode={code}"


def join_codes(codes, t):
    """'A, B e C' (pt) ou 'A, B, and C' (en)."""
    if len(codes) == 1:
        return codes[0]
    return ", ".join(codes[:-1]) + t["and"] + codes[-1]


def faq_list(h):
    courses = live_courses()
    both = [c["code"] for c in courses if len(c["url"]) == 2]
    only = [c["code"] for c in courses if len(c["url"]) == 1]
    ans = h["lang_some"].format(both=join_codes(both, h), only=join_codes(only, h)) if only else h["lang_all"]
    vid = h["video_live"] if VIDEO["status"] == "live" else h["video_soon"]
    return [(q, a.replace("{lang_answer}", ans).replace("{video_answer}", vid)) for q, a in h["faq"]]


def eff_lang(c, lang):
    """Idioma que o card mostra: o da página, ou o único que o curso tem."""
    return lang if lang in c["url"] else next(iter(c["url"]))


def fmt_num(n, sep):
    return f"{n:,}".replace(",", sep)


def clean_url(c, lang):
    return c["url"][lang].split("?")[0]


def svg(paths, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 24 24" aria-hidden="true">{paths}</svg>'


# ---------- partes comuns ----------

def head(page, lang, title, description, ld):
    t = TEXT[lang]
    path = PAGES[page][lang]
    p = prefix(path)
    url = SITE + path
    other = "en" if lang == "pt" else "pt"
    og = SITE + "img/" + OG_IMAGE[page][lang]
    gsv = f'\n  <meta name="google-site-verification" content="{e(GOOGLE_SITE_VERIFICATION)}">' if GOOGLE_SITE_VERIFICATION else ""
    return f'''<!DOCTYPE html>
<html lang="{t["html_lang"]}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; media-src 'self'; font-src 'self'; base-uri 'self'; form-action 'none'; object-src 'none'; upgrade-insecure-requests">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="author" content="{PROFILE["name"]}">
  <meta name="robots" content="index, follow, max-image-preview:large">{gsv}
  <link rel="canonical" href="{url}">
  <link rel="alternate" hreflang="pt-BR" href="{SITE + PAGES[page]["pt"]}">
  <link rel="alternate" hreflang="en" href="{SITE + PAGES[page]["en"]}">
  <link rel="alternate" hreflang="x-default" href="{SITE + PAGES[page]["pt"]}">
  <meta name="theme-color" content="#070b16">
  <link rel="icon" href="{p}favicon.svg" type="image/svg+xml">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{PROFILE["name"]}">
  <meta property="og:locale" content="{t["og_locale"]}">
  <meta property="og:locale:alternate" content="{TEXT[other]["og_locale"]}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{og}">
  <link rel="preload" href="{p}fonts/bricolage-grotesque-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{p}fonts/instrument-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{p}style.css?v={VERSION}">
  <script type="application/ld+json">
{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False, indent=1)}
  </script>
</head>'''


def topbar(page, lang):
    t = TEXT[lang]
    path = PAGES[page][lang]
    other = "en" if lang == "pt" else "pt"
    home = rel(path, PAGES["home"][lang])
    other_href = rel(path, PAGES[page][other])

    def lang_link(code):
        here = code == lang
        href = "./" if here else other_href
        label = t["lang_pt"] if code == "pt" else t["lang_en"]
        hl = "pt-BR" if code == "pt" else "en"
        cur = ' aria-current="page"' if here else ""
        return f'<a href="{href}" hreflang="{hl}" lang="{hl}"{cur}>{FLAGS[code]}<span class="lang-code">{code.upper()}</span><span class="lang-name">{label}</span></a>'

    items = [
        ("simulados", "#simulados" if page == "home" else home + "#simulados", False),
        ("articles", rel(path, PAGES["articles"][lang]), page == "articles"),
        ("podcast", rel(path, PAGES["podcast"][lang]), page == "podcast"),
    ]
    cur_attr = ' aria-current="page"'
    nav = "".join(f'<a href="{href}"{cur_attr if cur else ""}>{e(t["nav"][k])}</a>' for k, href, cur in items)
    return f'''
<body>
  <a class="skip" href="#conteudo">{e(t["skip"])}</a>

  <div class="hint" id="hint" hidden data-lang="{lang}">
    <span lang="{TEXT[other]["html_lang"]}">{e(t["hint"])}</span>
    <a href="{other_href}" hreflang="{TEXT[other]["html_lang"]}" lang="{TEXT[other]["html_lang"]}">{e(t["hint_link"])} &rarr;</a>
    <button type="button" id="hint-close" aria-label="{e(t["hint_close"])}">&times;</button>
  </div>

  <header class="topbar">
    <a class="brand" href="{home}"><span class="hex" aria-hidden="true"></span>{PROFILE["name"]}</a>
    <nav class="nav" aria-label="{e(t["nav_label"])}">{nav}</nav>
    <nav class="lang" translate="no" aria-label="{e(t["lang_label"])}">{lang_link("pt")}{lang_link("en")}</nav>
  </header>
'''


def footer(page, lang):
    t = TEXT[lang]
    p = prefix(PAGES[page][lang])
    links = "".join(f'<a href="{PROFILE[k]}" target="_blank" rel="noopener">{e(label)}</a>' for k, label in t["footer_links"])
    return f'''
  <footer>
    <nav class="social" aria-label="Links">{links}</nav>
    <p>{e(t["disclaimer"])}</p>
    <p>&copy; <span data-year>{datetime.date.today().year}</span> {PROFILE["name"]}</p>
  </footer>

  <script src="{p}site.js?v={VERSION}" defer></script>
</body>
</html>
'''


def listen_row(lang, p):
    """Botões do podcast com os logos oficiais, sem alteração: Spotify verde sobre preto e Deezer branco e roxo."""
    t = TEXT[lang]
    sp_cap, sp_aria = t["listen"]["spotify"]
    dz_cap, dz_aria = t["listen"]["deezer"]
    return f'''<div class="listen-row">
          <a class="lb" href="{PROFILE["spotify"]}" target="_blank" rel="noopener" aria-label="{e(sp_aria)}"><span class="lb-cap">{e(sp_cap)}</span><img src="{p}img/spotify-logo.svg?v={VERSION}" width="102" height="28" alt=""></a>
          <a class="lb" href="{PROFILE["deezer"]}" target="_blank" rel="noopener" aria-label="{e(dz_aria)}"><span class="lb-cap">{e(dz_cap)}</span><img src="{p}img/deezer-logo.png?v={VERSION}" width="100" height="28" alt=""></a>
        </div>'''


def art_thumb(a, p, cls="art-thumb"):
    plat = PLATFORMS[a["platform"]]
    if a.get("cover"):
        return f'<div class="{cls} has-cover" aria-hidden="true"><img class="art-cover" src="{p}img/{a["cover"]}?v={VERSION}" width="960" height="540" loading="lazy" decoding="async" alt=""><span class="art-plat">{plat["name"]}</span></div>'
    return f'<div class="{cls}" aria-hidden="true">{svg(TOPIC_ICONS[a["topic"]], "art-ico")}<span class="art-plat">{plat["name"]}</span></div>'


def art_card(a, lang, heading="h3", p=""):
    t = TEXT[lang]
    plat = PLATFORMS[a["platform"]]
    hl = "pt-BR" if a["lang"] == "pt" else "en"
    aria = t["art_aria"].format(title=a["title"], platform=plat["name"])
    return f'''
        <li class="art t-{a["topic"]}">
          {art_thumb(a, p)}
          <div class="art-body">
            <p class="art-meta"><span class="art-tag">{e(a["tag"][lang])}</span>{f'<span class="art-lang">{plat["name"]}</span>' if a.get("cover") else ""}<span class="art-lang">{e(t["art_lang"][a["lang"]])}</span></p>
            <{heading}><a href="{e(a["url"])}" target="_blank" rel="noopener" lang="{hl}" aria-label="{e(aria)}">{e(a["title"])}</a></{heading}>
            <p class="art-sum">{e(a["summary"][lang])}</p>
            <span class="art-read" aria-hidden="true">{e(plat["read"][lang])} {ARROW_OUT}</span>
          </div>
        </li>'''


def cta_band(page, lang, h):
    path = PAGES[page][lang]
    href = rel(path, PAGES["home"][lang]) + "#simulados"
    return f'''
    <section class="cta-band" aria-labelledby="cta-h">
      <div>
        <h2 id="cta-h">{e(h["cta_h2"])}</h2>
        <p>{e(h["cta_p"])}</p>
      </div>
      <a class="cta" href="{href}">{e(h["cta_btn"])} {ARROW_RIGHT}</a>
    </section>'''


def person_ld(lang):
    return {"@type": "Person", "@id": SITE + "#guilherme", "name": PROFILE["name"],
            "jobTitle": "Senior Software Engineer" if lang == "en" else "Engenheiro de Software Sênior",
            "description": "AWS Golden Jacket · Microsoft Certified: Azure Solutions Architect Expert",
            "image": SITE + "img/foto-v2.webp",
            "sameAs": [PROFILE[k] for k in ("linkedin", "credly", "builder", "medium", "spotify", "deezer")]}


# ---------- página inicial ----------

def course_card(c, lang, p, i):
    h = TEXT[lang]["home"]
    el = eff_lang(c, lang)            # idioma do card nesta página
    both = len(c["url"]) == 2          # só mostra o botão PT / EN se o curso existe nos dois
    loading = 'fetchpriority="high"' if i < 2 else 'loading="lazy"'
    alt = e(h["img_alt"].format(full=c["full"], code=c["code"]))
    data = " ".join(
        f'data-href-{l}="{e(course_link(c, l))}" data-img-{l}="{p}img/{c["id"]}-{l}.webp?v={VERSION}" '
        f'data-btn-{l}="{e(h["btn_by_lang"][l])}" data-aria-{l}="{e(h["aria_by_lang"][l].format(code=c["code"], name=c["name"]))}"'
        for l in ("pt", "en")) if both else ""
    meta = h["meta"].format(q=c["q"]) + ("" if both else h["meta_only"].get(el, ""))
    toggle = "".join(
        f'<button type="button" data-set="{l}" lang="{"pt-BR" if l == "pt" else "en"}" aria-pressed="{"true" if l == lang else "false"}">{l.upper()}</button>'
        for l in ("pt", "en")) if both else ""
    return f'''
          <li class="card c-{c["id"]} lv-{c["level"]["en"].lower()}" id="c-{c["id"]}"{" " + data if data else ""}>
            <div class="card-media"><img src="{p}img/{c["id"]}-{el}.webp?v={VERSION}" width="750" height="422" {loading} decoding="async" alt="{alt}"></div>
            <div class="card-body">
              <div class="card-meta"><img class="card-badge" src="{p}img/badge-{c["id"]}.webp?v={VERSION}" width="240" height="240" alt="" loading="lazy"><span class="code">{c["code"]}</span><span class="level">{c["level"][lang]}</span></div>
              <h4><a href="{e(course_link(c, el))}" target="_blank" rel="noopener" aria-label="{e(h["aria_by_lang"][el].format(code=c["code"], name=c["name"]))}">{c["name"]}</a></h4>
              <p class="tag">{e(c["tag"][lang])}</p>
              <p class="desc">{e(c["desc"][lang])}</p>
              <div class="facts-row">
                <p class="facts">{e(meta)}</p>
                {f'<div class="clang" role="group" aria-label="{e(h["course_lang_label"])}" hidden>{toggle}</div>' if both else ""}
              </div>
              <span class="btn" aria-hidden="true"><span class="btn-label">{e(h["btn_by_lang"][el])}</span> {ARROW_OUT}</span>
            </div>
          </li>'''


def providers_html(lang, p):
    h = TEXT[lang]["home"]
    tabs, panels = [], []
    i = 0
    for k, pr in enumerate(PROVIDERS):
        pid = pr["id"]
        if pr["status"] == "live":
            cs = [c for c in COURSES if c["provider"] == pid]
            n = len(cs)
            count = h["count"][0 if n == 1 else 1].format(n=n)
            tabs.append(f'<button type="button" role="tab" id="tab-{pid}" aria-controls="{pid}" aria-selected="{"true" if k == 0 else "false"}"><img class="tab-badge" src="{p}img/badge-{pr["tab_badge"]}.webp?v={VERSION}" width="240" height="240" alt="">{e(pr["name"])}<span class="n">{n}</span></button>')
            cards = "".join(course_card(c, lang, p, i + j) for j, c in enumerate(cs))
            i += n
            panels.append(f'''
      <div class="ppanel" id="{pid}" role="tabpanel" aria-labelledby="tab-{pid}">
        <div class="phead"><h3>{e(pr["h3"][lang])}</h3><p>{e(count)} · {e(pr["blurb"][lang])}</p>
          <ul class="pbadges" aria-hidden="true">{"".join(f'<li><a href="#c-{c["id"]}" tabindex="-1"><img src="{p}img/badge-{c["id"]}.webp?v={VERSION}" width="240" height="240" alt="" loading="lazy"><span>{c["code"]}</span></a></li>' for c in cs)}</ul></div>
        <ul class="grid">{cards}
        </ul>
      </div>''')
        else:
            tabs.append(f'<button type="button" role="tab" id="tab-{pid}" aria-controls="{pid}" aria-selected="false" class="is-soon">{e(pr["name"])}<span class="soon">{e(h["soon"])}</span></button>')
            panels.append(f'''
      <div class="ppanel ppanel-soon" id="{pid}" role="tabpanel" aria-labelledby="tab-{pid}">
        <div class="soon-box">
          <h3>{e(pr["h3"][lang])}</h3>
          <p>{e(h["soon_p"])}</p>
          <a class="pill-link" href="{PROFILE["linkedin"]}" target="_blank" rel="noopener">{svg(LINK_ICONS["linkedin"])}{e(h["soon_btn"])}</a>
        </div>
      </div>''')
    return f'''
      <div class="ptabs" role="tablist" aria-label="{e(h["tabs_label"])}" hidden>{"".join(tabs)}</div>{"".join(panels)}'''


PLAY_ICON = '<circle cx="12" cy="12" r="9"/><path d="M10.2 8.6v6.8l5.6-3.4z"/>'


def videos_html(lang, p):
    """Seção 'Cursos em vídeo': em breve (link do simulado do mesmo exame) ou publicado (link do curso)."""
    h = TEXT[lang]["home"]
    c = next(x for x in COURSES if x["id"] == VIDEO["course"])
    live = VIDEO["status"] == "live" and VIDEO["url"]
    code = c["code"].replace("-", "\u2011")   # hífen que não quebra (CLF‑C02 não se parte no celular)
    exam = f'<li><a class="pill-link" href="{e(course_link(c, eff_lang(c, lang)))}" target="_blank" rel="noopener">{svg(ICONS[0])}{e(h["vid_btn_exam"].format(code=code))}</a></li>'
    if live:
        tag = h["vid_new"]
        links = f'<li><a class="cta" href="{e(VIDEO["url"])}" target="_blank" rel="noopener">{e(h["vid_btn_live"])} {ARROW_OUT}</a></li>' + exam
    else:
        tag = h["vid_soon"]
        links = exam + f'<li><a class="pill-link" href="{PROFILE["linkedin"]}" target="_blank" rel="noopener">{svg(LINK_ICONS["linkedin"])}{e(h["vid_follow"])}</a></li>'
    fact_icons = (ICONS[2], ICONS[0], ICONS[3])   # relógio, check, grade
    facts = ('<ul class="vid-facts">' + "".join(f'<li>{svg(fact_icons[i % 3])}{e(t)}</li>' for i, t in enumerate(h["vid_facts"])) + '</ul>') if live else ""
    les = VIDEO.get("lesson") if live else None
    if les:
        # aula de verdade: só baixa quando a pessoa aperta o play (preload none), com a capa do curso por cima
        media = f'''<figure class="vid-fig">
        <div class="vid-media has-video">
          <video class="vid-video" controls preload="none" playsinline poster="{p}{les["poster"]}?v={VERSION}" aria-label="{e(h["vid_aria"])}">
            <source src="{p}{les["src"]}?v={VERSION}" type="video/mp4">
            <track kind="captions" src="{p}{les["vtt"]}?v={VERSION}" srclang="pt" label="Português">
          </video>
          <button class="vid-play" type="button" aria-label="{e(h["vid_play"])}"></button>
        </div>
        <figcaption class="vid-note">{e(h["vid_note"])}</figcaption>
      </figure>'''
    else:
        media = f'''<div class="vid-media" aria-hidden="true">
        <img class="vid-badge" src="{p}img/badge-{c["id"]}.webp?v={VERSION}" width="240" height="240" alt="" loading="lazy">
        <span class="vid-play"></span><span class="vid-bar"><i></i></span><span class="vid-time">05:12</span>
      </div>'''
    return f'''
    <section class="videos" id="cursos-em-video" aria-labelledby="videos-h">
      {media}
      <div class="vid-body">
        <p class="kicker">{e(h["vid_kicker_live"] if live else h["vid_kicker"])} <span class="vid-tag">{e(tag)}</span></p>
        <h2 id="videos-h">{e(h["vid_h2_live"] if live else h["vid_h2"])}</h2>
        <p class="vid-p">{e(h["vid_p_live"] if live else h["vid_p"])}</p>{facts}
        <ul class="follow">{links}</ul>
      </div>
    </section>'''


def home_ld(lang):
    h = TEXT[lang]["home"]
    path = PAGES["home"][lang]
    url = SITE + path
    courses = live_courses()
    items = [{"@type": "ListItem", "position": i + 1, "item": {
        "@type": "Course", "name": f'{c["full"]} ({c["code"]})', "description": c["desc"][lang],
        "url": clean_url(c, eff_lang(c, lang)), "inLanguage": TEXT[eff_lang(c, lang)]["html_lang"],
        "image": SITE + f'img/{c["id"]}-{eff_lang(c, lang)}.webp',
        "provider": {"@type": "Organization", "name": "Udemy", "sameAs": "https://www.udemy.com"},
        "creator": {"@id": SITE + "#guilherme"}}} for i, c in enumerate(courses)]
    return [
        {"@type": "WebPage", "@id": url, "url": url, "name": h["title"], "description": h["description"].format(n=len(courses)),
         "inLanguage": TEXT[lang]["html_lang"], "author": {"@id": SITE + "#guilherme"}, "primaryImageOfPage": SITE + "img/" + OG_IMAGE["home"][lang]},
        person_ld(lang),
        {"@type": "ItemList", "name": h["list_name"], "itemListElement": items},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_list(h)]},
    ]


def home(lang):
    t = TEXT[lang]
    h = t["home"]
    path = PAGES["home"][lang]
    p = prefix(path)
    courses = live_courses()
    n = len(courses)
    stat_values = (str(n), str(5 * n), fmt_num(sum(5 * c["q"] for c in courses), h["thousands"]))
    stats = "".join(f'<li><strong>{e(v)}</strong><span>{e(l)}</span></li>' for v, l in zip(stat_values, h["stat_labels"]))
    badges = "".join(f'<li><img src="{p}img/badge-{c["id"]}.webp?v={VERSION}" width="240" height="240" alt="" loading="lazy"></li>' for c in courses)
    benefits = "".join(f'''
        <li>{svg(ICONS[i], "ico")}<h3>{e(bh)}</h3><p>{e(bd)}</p></li>''' for i, (bh, bd) in enumerate(h["benefits"]))
    arts = "".join(art_card(next(a for a in ARTICLES if a["id"] == k), lang, p=p) for k in HOME_ARTICLES)
    faq = "".join(f'''
        <details><summary>{e(q)}</summary><p>{e(a)}</p></details>''' for q, a in faq_list(h))
    author_links = "".join(f'<li><a class="pill-link" href="{PROFILE[k]}" target="_blank" rel="noopener">{svg(LINK_ICONS[k])}{e(label)}</a></li>' for k, label in h["author_links"])
    arts_href = rel(path, PAGES["articles"][lang])
    body = f'''
  <main id="conteudo">
    <section class="hero">
      <div class="hero-photo"><img src="{p}img/foto-v2.webp?v={VERSION}" width="280" height="280" alt="{e(t["photo_alt"])}"></div>
      <p class="eyebrow">{e(h["eyebrow"])}</p>
      <h1>{h["h1"]}</h1>
      <p class="lede">{e(h["lede"])}</p>
      <a class="cta" href="#simulados">{e(h["cta"])} {ARROW_DOWN}</a>
      <ul class="stats">{stats}</ul>
      <ul class="badges" aria-hidden="true">{badges}</ul>
    </section>
{videos_html(lang, p)}

    <section class="courses" id="simulados" aria-labelledby="courses-h">
      <p class="kicker">{e(h["courses_kicker"])}</p>
      <h2 id="courses-h">{e(h["courses_h2"])}</h2>{providers_html(lang, p)}
      <p class="switch-note">{e(h["courses_note"])}</p>
    </section>

    <section class="benefits" aria-labelledby="benefits-h">
      <h2 id="benefits-h">{e(h["benefits_h2"])}</h2>
      <ul>{benefits}
      </ul>
    </section>

    <section class="articles" aria-labelledby="arts-h">
      <div class="sec-head">
        <div><p class="kicker">{e(h["arts_kicker"])}</p><h2 id="arts-h">{e(h["arts_h2"])}</h2></div>
        <div class="sec-tools">
          <a class="more" href="{arts_href}">{e(h["arts_more"])} {ARROW_RIGHT}</a>
          <div class="car-nav" data-target="arts-track" hidden>
            <button type="button" class="car-btn" data-dir="-1" aria-controls="arts-track" aria-label="{e(h["car_prev"])}">{ARROW_LEFT}</button>
            <button type="button" class="car-btn" data-dir="1" aria-controls="arts-track" aria-label="{e(h["car_next"])}">{ARROW_RIGHT}</button>
          </div>
        </div>
      </div>
      <div class="car-track" id="arts-track" role="region" aria-label="{e(h["car_label"])}" tabindex="0">
        <ul class="arts arts-car">{arts}
        </ul>
      </div>
    </section>

    <section class="podcast" aria-labelledby="podcast-h">
      <img src="{p}img/podcast-capa.webp?v={VERSION}" width="600" height="600" loading="lazy" decoding="async" alt="{e(t["pod_alt"])}">
      <div>
        <p class="kicker">{e(h["pod_kicker"])}</p>
        <h2 id="podcast-h">AWS em 5 Minutos</h2>
        <p class="pod-p">{e(h["pod_p"])}</p>
        {listen_row(lang, p)}
      </div>
    </section>

    <section class="author" aria-labelledby="author-h">
      <img src="{p}img/foto.webp?v={VERSION}" width="150" height="150" alt="" loading="lazy">
      <div>
        <p class="kicker">{e(h["author_kicker"])}</p>
        <h2 id="author-h">{e(h["author_h2"])}</h2>
        <p>{e(h["author_p"])}</p>
        <ul class="author-links">{author_links}</ul>
      </div>
    </section>

    <section class="faq" aria-labelledby="faq-h">
      <h2 id="faq-h">{e(h["faq_h2"])}</h2>{faq}
    </section>
  </main>
'''
    return head("home", lang, h["title"], h["description"].format(n=n), home_ld(lang)) + topbar("home", lang) + body + footer("home", lang)


# ---------- artigos ----------

def articles(lang):
    t = TEXT[lang]
    a = t["articles"]
    path = PAGES["articles"][lang]
    url = SITE + path
    follow = "".join(f'<li><a class="pill-link" href="{PROFILE[k]}" target="_blank" rel="noopener">{svg(LINK_ICONS[k])}{e(label)}</a></li>' for k, label in a["follow"])
    p = prefix(path)
    feat = ARTICLES[0]
    fplat = PLATFORMS[feat["platform"]]
    fhl = "pt-BR" if feat["lang"] == "pt" else "en"
    featured = f'''
    <article class="art art-feature t-{feat["topic"]}">
      {art_thumb(feat, p, "art-thumb art-feature-media")}
      <div class="art-body">
        <p class="art-meta"><span class="art-tag">{e(feat["tag"][lang])}</span><span class="art-lang">{fplat["name"]}</span><span class="art-lang">{e(t["art_lang"][feat["lang"]])}</span></p>
        <h2 class="art-feature-h"><a href="{e(feat["url"])}" target="_blank" rel="noopener" lang="{fhl}" aria-label="{e(t["art_aria"].format(title=feat["title"], platform=fplat["name"]))}">{e(feat["title"])}</a></h2>
        <p class="art-sum">{e(feat["summary"][lang])}</p>
        <span class="art-read" aria-hidden="true">{e(fplat["read"][lang])} {ARROW_OUT}</span>
      </div>
    </article>'''
    cards = "".join(art_card(x, lang, p=p) for x in ARTICLES[1:])
    ld = [
        {"@type": "CollectionPage", "@id": url, "url": url, "name": a["title"], "description": a["description"],
         "inLanguage": t["html_lang"], "author": {"@id": SITE + "#guilherme"}, "primaryImageOfPage": SITE + "img/" + OG_IMAGE["articles"][lang],
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "item": {
                 "@type": "Article", "headline": x["title"], "url": x["url"], "description": x["summary"][lang],
                 "inLanguage": TEXT[x["lang"]]["html_lang"], "author": {"@id": SITE + "#guilherme"},
                 "publisher": {"@type": "Organization", "name": PLATFORMS[x["platform"]]["name"]}}} for i, x in enumerate(ARTICLES)]}},
        person_ld(lang),
    ]
    body = f'''
  <main id="conteudo">
    <section class="page-hero">
      <p class="kicker">{e(a["kicker"])}</p>
      <h1>{e(a["h1"])}</h1>
      <p class="lede">{e(a["lede"])}</p>
      <ul class="follow">{follow}</ul>
    </section>

    <section class="articles" aria-labelledby="all-h">{featured}
      <h2 id="all-h" class="sr-only">{e(a["list_h2"])}</h2>
      <ul class="arts">{cards}
      </ul>
    </section>
{cta_band("articles", lang, a)}
  </main>
'''
    return head("articles", lang, a["title"], a["description"], ld) + topbar("articles", lang) + body + footer("articles", lang)


# ---------- podcast ----------

def podcast(lang):
    t = TEXT[lang]
    d = t["podcast"]
    path = PAGES["podcast"][lang]
    p = prefix(path)
    url = SITE + path
    steps = "".join(f'<li><span class="step-n">{i + 1}</span>{e(s)}</li>' for i, s in enumerate(d["format"]))
    ld = [
        {"@type": "WebPage", "@id": url, "url": url, "name": d["title"], "description": d["description"],
         "inLanguage": t["html_lang"], "author": {"@id": SITE + "#guilherme"}, "primaryImageOfPage": SITE + "img/" + OG_IMAGE["podcast"][lang]},
        {"@type": "PodcastSeries", "name": "AWS em 5 Minutos", "description": d["description"], "url": PROFILE["spotify"],
         "sameAs": [PROFILE["spotify"], PROFILE["deezer"]], "inLanguage": "pt-BR", "image": SITE + "img/podcast-capa.webp",
         "author": {"@id": SITE + "#guilherme"}},
        person_ld(lang),
    ]
    body = f'''
  <main id="conteudo">
    <section class="pod-hero">
      <img class="pod-cover" src="{p}img/podcast-capa.webp?v={VERSION}" width="600" height="600" fetchpriority="high" decoding="async" alt="{e(t["pod_alt"])}">
      <div>
        <p class="kicker">{e(d["kicker"])}</p>
        <h1>AWS em 5 Minutos</h1>
        <p class="lede">{e(d["lede"])}</p>
        {listen_row(lang, p)}
      </div>
    </section>

    <section class="pod-format" aria-labelledby="format-h">
      <h2 id="format-h">{e(d["format_h2"])}</h2>
      <ol class="steps">{steps}</ol>
    </section>

{cta_band("podcast", lang, d)}
  </main>
'''
    return head("podcast", lang, d["title"], d["description"], ld) + topbar("podcast", lang) + body + footer("podcast", lang)


def sitemap():
    urls = []
    for page in PAGES:
        alts = (f'    <xhtml:link rel="alternate" hreflang="pt-BR" href="{SITE + PAGES[page]["pt"]}"/>\n'
                f'    <xhtml:link rel="alternate" hreflang="en" href="{SITE + PAGES[page]["en"]}"/>\n'
                f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE + PAGES[page]["pt"]}"/>\n')
        for lang in ("pt", "en"):
            urls.append(f'  <url>\n    <loc>{SITE + PAGES[page][lang]}</loc>\n{alts}  </url>\n')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "".join(urls) + '</urlset>\n')


BUILDERS = {"home": home, "articles": articles, "podcast": podcast}

if __name__ == "__main__":
    written = []
    for page, build in BUILDERS.items():
        for lang in ("pt", "en"):
            out = ROOT / PAGES[page][lang] / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(build(lang), encoding="utf-8")
            written.append(str(out.relative_to(ROOT)))
    (ROOT / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    print("ok:", ", ".join(written + ["sitemap.xml"]))
