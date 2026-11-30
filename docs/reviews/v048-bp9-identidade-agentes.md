---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bp9-identidade-agentes
commit: 0d935a5bbe4c3711048511c2b8628d94fefb8297
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.759, guia de identidade dos agentes, PR 1059, 1ª rodada e volta 1)

Classe C (corrigida na volta 1; `forge-check classe --base c7616aea`: o modelo em `templates/projeto/docs/engineering/` é configuração do projeto; portões review, QA e segurança no mesmo head, mais CI), só texto: `docs/identidade-agentes.md` (45 linhas, novo), `templates/projeto/docs/engineering/identidade-agentes.md` (7 linhas, novo) e `changelog.d/v048-bp9-identidade-agentes.md`. Base develop c7616aea; um commit (d673dd8a), nenhum hook, script, teste, workflow nem guarda; sem mutante.

Lido contra o desenho `docs/propostas/bp9-identidade-agentes.md`, o passo a passo vigente `docs/token-dos-agentes.md` e a ADR 0009 (linhas 63 e 89), no head d673dd8a.

- `R-NEUTRO`: sem nome de projeto, pessoa, stack ou endereço; placeholders `<dono>/<repo>`. Ok.
- `R-CONFORMIDADE`: o guia não pede credencial ao agente, diz que só o dono executa, que ruleset, check, segredo e `environment` seguem dele e que o token fica fora do alcance do agente. Não afrouxa proteção. Ok.
- `R-CUSTO`: opções gratuitas; a falta de proteção de branch em repositório privado no plano gratuito está correta e a subida de plano fica com o dono. Ok.
- Fatos do GitHub conferidos: `repo` classic alcança todo repositório do robô; fine-grained só alcança a própria conta ou organização (bate com a ADR 0009:89); token de instalação de App vale 1 hora; `workflow` exigido para `.github/workflows/`; `.permissions` traz `admin`; Bypass list de ruleset aceita papéis e Apps.

## Achados da rodada 1 (resolvidos na volta 1, 0d935a5b)
- A1 (resolvido em `0d935a5b`) docs/identidade-agentes.md:28 · Passos 3-4 valem só para A e B: na C o token de instalação expira em 1 hora e colado no arquivo de ambiente para de valer na sessão seguinte; o gerador não existe (linha 45, cartão próprio). Dizer que C depende do gerador e que, até ele, valem A ou B.
- A2 (resolvido em `0d935a5b`) docs/identidade-agentes.md:29 · "guardar o valor antigo" sem dizer onde; `docs/token-dos-agentes.md` manda ao gerenciador de senhas. Dizer o mesmo, para o token do dono não ir a arquivo solto.
- A3 (resolvido em `0d935a5b`) docs/identidade-agentes.md:36 · Na opção C o App pode estar na Bypass list por nome; conferir também que o App do agente não está nela, além de "Write" e "Maintain".
- A4 (resolvido em `0d935a5b`) docs/identidade-agentes.md:3 · Não cita `docs/token-dos-agentes.md`, o passo a passo vigente da opção A, e a linha 33 diverge dele e da ADR 0009:63 (autor segue o do dono; D4 do desenho pendente). Remeter à opção A e marcar o autor próprio como decisão do dono.

## Parecer da rodada 1 (d673dd8a)
Reprovado por A1: o ponto a olhar do brief pede que o que o guia diz sobre token esteja certo, e o caminho comum da seção "Como o dono troca o token" quebra para a opção C, que a tabela oferece como escolha pronta. Correção pequena, só texto, na linha 28 ou na linha 16. A2 a A4 não devolvem e viram cartão depois do merge se não entrarem nesta volta. Neutralidade, conformidade e custo estão certos.

- ci: d673dd8a08dba27924d04b13b55a68f667dff8f2 pendente na leitura (suíte partes 1-5 em andamento); parecer reprovado não depende dele.

## Volta 1 (0d935a5b)
Escopo: `d673dd8a..0d935a5b`, lido só por `forge-check parecer delta docs/reviews/v048-bp9-identidade-agentes.md` (domínio código e testes).
- delta lido: `docs/identidade-agentes.md` (+9 -8): linha 3 (remete à opção A), tabela linhas 14 e 16, regra comum da chave e do token (linha 22), parágrafo novo da linha 28, passos 4 e 5, autor dos commits (linha 34) e Bypass list (linha 37).
- fora do domínio, não relidos: os pareceres de QA, segurança e o da rodada 1.

Conferido no delta:
- A1 resolvido. Linhas 16 e 28 dizem que a C depende do gerador, que ainda não existe, e que até ele valem A ou B; os passos 3 a 5 ficam para A e B.
- A2 resolvido. Passo 4 manda o valor antigo ao gerenciador de senhas, como `docs/token-dos-agentes.md`.
- A3 resolvido. Linha 37 pede conferir que o App do agente não está na Bypass list, nem por nome.
- A4 resolvido. Linha 3 remete a `docs/token-dos-agentes.md`; linha 34 segue a ADR 0009 (autor do dono) e deixa o autor próprio como D4 pendente com o dono.
- A regra comum (linha 22) ficou mais exata: o token está no ambiente do processo do agente, e a contenção é escopo mínimo e validade curta. `R-NEUTRO`, `R-CONFORMIDADE` e `R-CUSTO` seguem certos; nada pede credencial nem afrouxa proteção.
- Nota sem achado: o passo 5 traz a conferência da C, embora a linha 28 restrinja os passos 3 a 5 a A e B; fica pronta para quando o gerador existir e não engana.

## Parecer
Aprovado no head 0d935a5b. Classe C: os três pareceres (review, QA, segurança) no mesmo head, mais o CI.

- ci: 0d935a5bbe4c3711048511c2b8628d94fefb8297 verde
