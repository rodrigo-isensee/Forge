---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-sem-forma-de-chave
commit: 74c74e80a57c904d81255346df8498273c50deb5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: receita do parecer sem forma de chave (PR 1420, E1.1663)

- ci: 74c74e80a57c904d81255346df8498273c50deb5 verde

Gatilhos: segredos e configuração (o teste novo lê os padrões do passo Segredo do CI, `scripts/verificar-contribuicao.sh:16`), controle do Forge (texto de skill lida pelos agentes).

## Conferência
- Diff `c47babc8..74c74e80`: 3 arquivos, 35 inserções, nenhuma remoção: `skills/briefs-e-conferencia/envio-de-parecer.md:15` (item 5), `tests/test_modelos_parecer_avisos_2.py:27-55` (classe `ReceitaDeEnvioSemFormaDeChave`, 3 testes) e o fragmento `changelog.d/v049-parecer-sem-forma-de-chave.md`. Nada em `scripts/`, `.github/`, `.githooks/` nem `tests/config.json`.
- O head atual do PR (`f9ad9606`) só soma o parecer de review (`docs/reviews/`) sobre `74c74e80`.
- CI de `74c74e80`: todos os checks `success` (o passo Segredo inclusive); os que esperam o parecer também já constam verdes neste sha.
- Os 3 testes da classe passam no head revisado (5 testes do arquivo, OK).

## Ataques e sondas (clone descartável em `/tmp`, formas de chave montadas em tempo de execução com valores falsos; nenhuma grava segredo real)
1. A receita e o teste escrevem forma de chave que o passo reprova? **Não explorável.** S1: passo Segredo sobre `c47babc8..74c74e80`: rc=0, sem achado. As amostras do teste (`tests/test_modelos_parecer_avisos_2.py:53`) são montadas por concatenação, e por isso a linha não casa nenhum padrão.
2. O teste fica verde se o bloco `segredos=(` mudar de forma e ficar sem padrões? **Não explorável.** S3, bloco vazio: falha (`1 < 7`, `:38`). S4, padrões entre aspas duplas: falha (`1 < 7`). S5, bloco numa linha só: erro (bloco não achado). S6, variável renomeada: erro. S7, um padrão removido: falha (`6 < 7`).
3. O teste deixa passar receita com forma de chave? **Não explorável.** S8, forma de chave de acesso de nuvem acrescentada à receita: falha, com o padrão no motivo. S9, forma de token de forja: falha. S10, mesma forma com a marca de exemplo: o passo a isenta (rc=0) e o teste falha mesmo assim: o teste é mais estrito que o passo, sem afrouxá-lo. S11, forma sem a marca: o passo reprova (rc=1, arquivo:linha, sem o valor).
4. O teste relaxa ou substitui o passo Segredo? **Não explorável.** S12: o teste só lê o script (sem escrita, subprocesso, variável de ambiente, `skip` nem `expectedFailure`); o diff não toca o script nem o workflow, e o passo continua sendo o portão no CI.
5. O texto afrouxa a regra de nunca colar segredo em parecer? **Não explorável.** O item 5 manda descrever a chave pela classe, sem escrevê-la, e não cita a marca de exemplo como saída: reforça a postura de que segredo nunca é exibido.

PA-7: AR-3 e AR-5 não se aplicam (o teste não monta trava de ambiente nem chama interpretador em caminho que decide); AR-9 conferido (numeração 1-5 da receita contínua).

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: git, gh (leitura), o próprio passo Segredo e o executor de testes. Lacuna: `gitleaks`, `zizmor`, `actionlint` e Semgrep CE fora do PATH.

## Parecer
Aprovado no head 74c74e80: a receita reforça a regra de não escrever segredo, e o teste lê o passo Segredo sem relaxá-lo, falhando quando o bloco de padrões perde a forma ou a receita ganha forma de chave.
