---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-fechar-enviadas
commit: 32522593bed65d53042cbaed61f83696ae92835c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049, PR 1513 (revalidação da volta E1.2349; E1.2360)

Delta lido (`forge-check parecer delta`, intervalo `ebc7d349..31db593b`): no domínio, só `scripts/jarvis:133` e `scripts/jarvis-forge:132` (`resto=$((10#$teto_limpeza - (SECONDS - inicio)))`); fora do domínio, os testes `tests/test_jarvis_limpa_wt.py`, `tests/test_jarvis_forge_limpeza.py` e a spec `tests/mutantes/v049-copia-fechar-enviadas-2.json`. De `32522593` ao head `31db593b`, só `docs/qa/` e `docs/reviews/`. A rodada anterior (reprovada em `77c5cde2`) fica no git.

- ci: 32522593bed65d53042cbaed61f83696ae92835c verde

## Estado dos achados anteriores
- A1 (bloqueante) fechado: `scripts/jarvis:133` faz a conta em base 10. A validação de `:32` (`^[0-9]{1,3}$`, de 1 a 300 em decimal) garante só dígitos, então o `10#` não recebe sinal nem texto. Sonda local: 080→80, 099→99, 010→10, 008→8, 001→1, 300→300; o `timeout 080` lê decimal (rc 0). A S1 da rodada anterior vira o teste `test_teto_080_fecha_com_o_rc_do_claude_e_as_duas_limpezas` (rc do claude, 1 sessão, as 2 limpezas), verde aqui e no CI.
- A2 (recomendado) fechado: a mesma correção em `scripts/jarvis-forge:132`; `test_teto_010_e_dez_segundos_no_enviadas` nos dois atalhos prova o teto de 10 s (não 8) no `--enviadas`. As duas guardas entram na spec de mutantes `-2`, verde no CI.

Nada novo aberto: a mudança é de uma expressão aritmética por atalho, sem entrada nova, sem caminho, rede nem credencial; `bash -n` e `shellcheck -S warning` limpos nos dois atalhos.

## Gatilhos
Gatilhos: execução fora do sandbox no atalho de todos os projetos, remoção de pasta, git e gh com a credencial do dono ao fechar, afrouxamento (D3 = 4b, LIMPEZA-AO-FIM-DO-ITEM).

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: git, gh (leitura), bash, shellcheck, os 4 testes novos do PR rodados à mão; a suíte inteira só no CI.

## Parecer
Aprovado: A1 e A2 fechados, nada novo no delta.
