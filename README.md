# VIOLENCE — implantação (proposta)

1. Revise os textos de privacidade e termos: confirme titular do e-mail de suporte já presente no manifesto, identidade do responsável, hospedagem, prazo de logs, rotina de exclusão, bases legais e transferências. Substitua os trechos marcados como proposta por informações reais antes de publicar. Não use dados policiais reais nos testes.
2. Publique este diretório como serviço Python no Render (ou hospedagem ASGI equivalente). Build: `pip install -r requirements.txt`. Start: `uvicorn server:app --host 0.0.0.0 --port $PORT --no-access-log`. Confirme preço/plano antes de contratar. Não há domínio reservado.
3. Verifique acesso HTTPS sem autenticação a `/`, `/suporte`, `/privacidade`, `/termos`, `/health`; teste MCP em `/mcp` com o MCP Inspector ou cliente compatível. Os modelos estão em `modelos.json` e o servidor aceita somente tipos enumerados. Confirme que a hospedagem não registra corpos de requisições.
4. Com a URL real, preencha os campos interface.websiteURL, supportURL, privacyPolicyURL e termsOfServiceURL no portal/manifests. Endpoint MCP: URL real + `/mcp`. Autenticação: none, somente para catálogo público. Não inclua URL fictícia.
5. No portal, utilize o fluxo de plugin com MCP remoto; faça scan das ferramentas, revise anotações, justificativas e testes. A ferramenta listar_modelos é somente leitura do catálogo local; consultar_modelo retorna apenas um modelo genérico selecionado por enum. Não há escrita, exclusão ou comunicação com terceiros por essas ferramentas. Submeta apenas após confirmar política de privacidade e funcionamento.
6. Testes de exemplo: “Liste os tipos de modelos disponíveis”; “Consulte o modelo em branco de termo de declaração”; “Consulte o checklist de dinâmica dos fatos”. Esperado: catálogo ou modelo sem dados pessoais, sem registrar ocorrência.

Este pacote contém fonte de hospedagem, não é um ZIP de plugin instalável. O plugin privado original permanece separado. O servidor depende do SDK MCP e precisa de teste real após instalação de dependências. Nenhuma publicação ou aprovação foi efetuada.

Documentação: https://developers.openai.com/plugins/deploy/submission ; https://developers.openai.com/plugins/deploy/app-review
