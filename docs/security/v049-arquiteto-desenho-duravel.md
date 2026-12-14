---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-arquiteto-desenho-duravel
commit: 746dee2e98c71fb9f6bfbc1ca60a6f79c80190b7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2074, PR 1468, arquiteto grava o desenho citado em pasta durável, head 746dee2e)

Gatilhos: instrução de agente (texto de `agents/software-architect.md`), sem regra de `docs/regras/` nem item de `tests/config.json` tocado.

## Resumo
1.ª rodada, intervalo `28135203...746dee2e` (1 commit de código, 4 arquivos). Depois dele só entram os pareceres de review e QA (6c638b59, 7d4e0515); `git diff 746dee2e HEAD -- agents tests` vazio.

- ci: 746dee2e98c71fb9f6bfbc1ca60a6f79c80190b7 verde

**Linha nova (`agents/software-architect.md:15`).** Manda gravar desenho, ataque ou parecer prévio citado por cartão em `docs/architecture/` ou na pasta de controle do pedido antes de a etapa fechar. Não abre destino novo de dado sensível: a pasta já é a do plano técnico e das ADRs, e o modelo de ameaças com os casos de abuso já é versionado em `docs/security/ameacas/`, que segue do `security-engineer` (a linha não dá ao arquiteto escrita em `docs/security/`; o hook `conformidade` continua reservando a pasta). "Ataque" aqui é o de desenho (contra um controle a construir), não exploit nem payload de produção; não há instrução de gravar segredo ou dado pessoal, e a regra de credencial só em `.env` do projeto segue intacta. No Forge, a pasta de controle fica em `~/.forge-contrib/docs/`, fora da árvore versionada. Ganho de integridade: a evidência citada por cartão deixa de depender do scratchpad da sessão.

**Corte do passo 3 (`:14`).** Os 3 caminhos saíram do agente e estão na skill carregada por ele (`skills: software-architecture`, `:6`): `skills/software-architecture/SKILL.md:12` (visão geral), `:22` (ADR) e `:37` (modelo de dados). Nenhuma instrução de segurança perde: a seção "Segurança e entrega" (`:35-37`), o princípio de segurança no desenho (`:27`), `gatilhos_seguranca` e o `## Critério de parada` (`:18`) seguem iguais; a troca "Seu papel é" por "Seu papel:" (`:9`) e a linha em branco removida em "Limites" são de forma.

**Neutralidade (R-NEUTRO).** O texto novo usa só caminhos genéricos (`docs/architecture/`, pasta de controle, scratchpad); `tests.test_forge.Neutralidade` OK aqui.

**Teste e mutante.** `TextosAQ3Arquiteto` (3 testes) OK. O mutante do `tests/mutantes/v049-arquiteto-desenho-duravel.json`, aplicado à mão (apaga a linha `:15`), derruba `test_desenho_citado_por_cartao_vai_para_pasta_duravel_no_passo_3_ou_4` (FAILED, failures=1); arquivo restaurado, árvore limpa.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

Ferramentas: leitura estática do diff e da skill `software-architecture`; `TextosAQ3Arquiteto`, `Neutralidade` e o mutante à mão rodados aqui; CI pelos checks do PR 1468 (suíte 1 a 10/10, baterias, instalação, catraca e teto de pulados em `pass`; pendente só `bateria (espera parecer)`).

Lacuna: gitleaks fora do PATH, não instalado (R-CUSTO). O diff é texto de instrução, teste e fragmento de changelog, sem forma de segredo.
