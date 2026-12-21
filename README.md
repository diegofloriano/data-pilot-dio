Entendendo o Desafio
Agora é a sua hora de praticar, aprender fazendo e construir o Data Pilot, um painel de vendas em Python que também conversa: você pergunta em português, e um agente de IA responde com as métricas que o seu código calculou.

Repositório Base:
o Expert indica o repositório com o código de cada etapa nas Aulas em vídeo. Confira o link lá.

Nas Aulas, o Expert parte de uma planilha de vendas de uma loja e monta a aplicação em camadas, sem framework de agentes: limpa o dado, calcula as métricas, desenha o painel e, por fim, liga o chat a um modelo de linguagem pelo OpenRouter.

O Que Criar
Uma aplicação com dois menus:

Um painel com receita total, pedidos, ticket médio e receita por mês, filtrável por categoria;
Uma conversa com os dados, em que o modelo escolhe sozinho qual função chamar para responder.
A regra que segura tudo: o Python calcula, a IA só explica. Por isso o modelo pode ser gratuito, e não inventa número.

Como Fazer
O código do Expert é o ponto de partida: você reproduz cada camada e depois escolhe uma melhoria.

Prepare o dado. Com o pandas, leia o sales.csv, converta datas, padronize o status, remova duplicados e crie a coluna de receita. Salve o arquivo limpo com ; como separador e vírgula como decimal, e leia do mesmo jeito;
Calcule as métricas. Uma função por pergunta de negócio, sempre sobre pedidos concluídos: receita, pedidos, ticket médio, clientes únicos e taxa de cancelamento;
Monte o painel. Cards e filtro no Streamlit, gráfico de receita mensal no Plotly. Rode com streamlit run, e não como um script Python comum;
Ligue o chat. Crie uma conta no OpenRouter, copie o .env.example para .env com a sua chave e o modelo gratuito openrouter/free;
Troque o contexto por ferramentas. Descreva cada função com nome, descrição e parâmetros, passe a lista ao modelo e execute a que ele pedir pelo nome.
O modelo gratuito tem limite de uso e varia de velocidade, então uma resposta falha às vezes. E, se trocar de modelo, confira no OpenRouter se ele suporta chamada de ferramentas.

Ideias para Evoluir
O Expert fecha as Aulas com quatro caminhos, e você escolhe um ou faz todos:

Uma métrica nova, como a receita média por cliente;
Um gráfico novo, como as cinco cidades que mais vendem;
Uma intenção nova: uma pergunta ligada a uma ferramenta nova, até com parâmetro, como um período de datas;
O portfólio do projeto, com README e prints, que o repositório do Expert ainda não tem.
Se você ainda está começando, tudo bem. Uma métrica nova, calculada certo e respondida no chat, vale mais que quatro melhorias pela metade.

Uma Ajuda durante o Caminho
Se a escolha de ferramenta do modelo não fizer sentido, o DIO Agent ajuda a entender:

Estou construindo um painel de vendas em Python com Streamlit e um chat que usa ferramentas pelo OpenRouter.
Criei uma ferramenta nova, mas o modelo nem sempre a escolhe quando faço a pergunta certa.
Me ajude a entender como a descrição da ferramenta influencia essa escolha e como testar isso.

Importante: não quero uma resposta pronta para copiar.
Quero entender o processo e construir minha própria solução.
O Que Entregar
Publique o projeto num repositório público na sua conta do GitHub e envie o link. No README.md, explique:

O que o Data Pilot faz, e de onde vêm os dados;
Como instalar, configurar o .env e rodar o app;
As ferramentas que o modelo pode chamar, e a melhoria que você escolheu.
Prints do painel e de uma conversa respondida contam muito. Evidência de que o app funciona é o que mais pesa no portfólio.

Antes de submeter, confira:

O .env está no .gitignore, e só o .env.example foi versionado;
Os números do chat batem com os do painel;
Todo arquivo e toda pasta citada no README existem e têm conteúdo;
O link enviado é o do repositório, não o de um arquivo dentro dele;
O repositório está na sua conta e público;
O nome do repositório ficou legível, em minúsculas e sem acento.
Resultado Esperado
Ao final, você terá uma análise de dados que se consulta em linguagem natural, com um agente que decide qual cálculo usar em vez de inventar a resposta. O repositório mostra o caminho inteiro, do dado cru até a ferramenta, e esse padrão serve para qualquer outra base.

Bons estudos e bom projeto 🚀
