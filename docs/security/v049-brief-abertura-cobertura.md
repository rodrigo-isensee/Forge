---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-abertura-cobertura
commit: 08030e40bf2e2471abb282fb83d3c53a78bd5c2e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049-brief-abertura-cobertura (PR 1617, E1.3063)

Diff `b9d8ba9a..08030e40`: 3 arquivos, 4 linhas acrescentadas, nenhuma removida. `skills/checagem-do-brief/por-tema.md:11` (item novo "Abertura de PR": PQ do autor com `forge-mutante --cobertura --base <Base-sha>` sem pendência antes do envio), `docs/engineering/brief-checklist.md:19` (item local do Forge BRIEF-ABERTURA-COBERTURA-ANTES: a catraca `--modo regras` com `rc=0` antes do envio) e o fragmento `changelog.d/v049-brief-abertura-cobertura.md`.

## Gatilhos
Gatilhos: regra de processo do Forge (checagem do brief que manda abrir PR de código); nenhum arquivo de `PROTEGIDOS` (`tests/catraca.py:48`) nem de `SENSIVEIS` no diff; nenhum código, hook, workflow ou script.

**Afrouxamento:** não há afrouxamento real. As duas linhas só acrescentam exigências ao brief (cobertura de mutantes e catraca antes do push); nenhuma linha de regra, invariante ou checagem sai nem fica mais branda. A frase "não volta ao review" (`por-tema.md:11`) trata do achado de cobertura corrigido antes do push, não dispensa portão: o review, o QA e a segurança seguem no head enviado (`R-REVIEW`). Os comandos citados existem: `tests/catraca.py:6` (modo `regras`, o padrão) e `bin/forge-mutante:5` (`--cobertura --base SHA`), ambos locais e sem custo (`R-CUSTO`). Neutralidade: a catraca, ferramenta própria do Forge, ficou na lista local (`brief-checklist.md`), fora da skill neutra (`R-NEUTRO`); o `forge-mutante` é do plugin, disponível aos projetos.

CI do head `08030e40` (PR 1617): todos os checks concluídos e verdes (suíte 10/10, instalação, mutação, catraca e conferência, árvore provada, teto de pulados); só `bateria (espera parecer)` pendente, à espera deste parecer.

## Achados

## Sondas

## Detalhe dos achados
Sem achado: mudança só de documentação de processo, sem superfície de ataque nova (sem entrada lida por máquina, sem execução, sem segredo).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `gh pr checks 1617`, `grep` nos comandos citados. Varredura de segredos não aplicável ao diff (só texto de processo, sem forma de chave).
