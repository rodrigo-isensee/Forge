---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-soltar-limpeza
commit: 5d1e601e70656e6c9d5a2e0436a178465205c1a4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1701, limpeza da pasta temporária do teste do atalho, E1.3686)

1ª rodada, head 5d1e601e. Li o diff inteiro contra a develop (base 66bf0d27): `tests/test_jarvis_soltar.py` (+59/-3) e o fragmento `changelog.d/v049-teste-soltar-limpeza.md`. Os atalhos `scripts/jarvis` e `scripts/jarvis-forge` não mudam, nem `hooks/`, `bin/`, `.github/`, `docs/regras/`, `tests/catraca.py` ou `tests/config.json`. CI do head pelo `gh pr checks 1701`: suíte 1 a 10, instalação, mutação, teto de pulados, catraca e bateria (passos, pareceres, verificações longas, suíte verde) verdes; só `bateria (espera parecer)` pendente, que espera os pareceres.

- ci: 5d1e601e70656e6c9d5a2e0436a178465205c1a4 verde

## Gatilhos
Gatilhos: nenhum (só teste; nenhum controle do Forge muda)

## Achados

## Sondas

## Detalhe dos achados
**Sobra processo depois do teste? Não, no caminho verde.** O cano criado em `tests/test_jarvis_soltar.py:229` é herdado por todo filho do atalho, e a limpeza (`:222-226`) só segue quando o último fecha a ponta. Medi 5 voltas dos 2 testes novos e dos 4 que usam `abrir_em_grupo`, procurando processos pela pasta temporária própria da medida no ambiente (com controle positivo): nenhum processo e nenhuma pasta restaram.

**E no caminho que reprova?** A espera acusa o filho, não o mata. Forcei esse caminho sem o sinal final do teste: o `gh` falso e o `timeout` dele seguiam vivos logo depois e tinham sumido 22 s depois, porque o `timeout 20` de `scripts/jarvis-forge:475` os encerra. A sobra tem prazo, e o teste fica vermelho.

**Algum caminho fora da pasta temporária é apagado? Não.** O diff não traz remoção nova por caminho: só o `cleanup` das pastas criadas por `tempfile.TemporaryDirectory` (`:87-88` e `:381-382`), que não segue link. O que o `gh` falso grava fica no `XDG_STATE_HOME` do mundo temporário e no registro da segunda pasta.

**Sinal em processo alheio?** O único sinal novo por pid (`:413`) usa o pid que o `gh` falso do próprio teste gravou, cerca de 1 s depois de nascer e com ele ainda dormindo. Sem registro, o teste cai antes do sinal. Os sinais de grupo já existiam e seguem no grupo criado pelo teste.

**Afrouxamento real: não.** Nenhuma asserção sai, não há `skip`, repetição nem erro de limpeza ignorado, e o filho que sobra passa a reprovar o teste. O teto de 30 s fica acima do prazo do `gh`, então só acusa o que não sairia sozinho.

**Sem fronteira de confiança.** O arquivo só roda na suíte, com ferramentas falsas; não lê dado de fora, não toca segredo nem dependência.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e dos trechos dos dois atalhos que abrem processo, os 6 testes afetados (OK) e a medida de sobras. Faltam no PATH gitleaks e semgrep (lacuna); o delta não traz segredo, dependência nem workflow.
