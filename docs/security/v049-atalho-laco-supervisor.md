---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-laco-supervisor
commit: ff0b3a560642e40d84321be65f1063b7fb28dba5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049 (PR 1416, laço supervisor do atalho `jarvis`, BP3 S1), rodada 2

Etapa E1.1635, revalidação por delta da volta 1 (E1.1639). A rodada 1 (parecer aprovado no `519becb3`, commit `97e153e7`) fica no git.

- ci: ff0b3a560642e40d84321be65f1063b7fb28dba5 verde

Gatilhos: atalho que reabre a sessão em modo automático sem ninguém olhando (proposta BP3, seção 8); nenhum item da lista da R-SEGURANCA.

## Delta lido
`forge-check parecer delta` de `519becb3..d7daea12`: no domínio só `scripts/jarvis` (1 linha); fora do domínio `tests/mutantes/v049-atalho-laco-supervisor.json` e `tests/test_sessao_automatica.py`; os commits `2a2b7ea4` e `d7daea12` só trazem os pareceres de review e de QA.

`scripts/jarvis:119`: o saneamento do nome do projeto no `quedas.log` passa de `[[:space:]]` para `[[:space:][:cntrl:]]`, a correção opcional da rodada 1. Fecha a recomendação em prosa da rodada 1 (ESC cru no registro). Não muda o laço, o vetor `args`, os códigos que reabrem, o teto nem a janela.

## Verificação do delta
Sem bloqueante; conferência da linha nova, em pasta temporária (`bash -c` com o nome `a\x1bb\x7fc\rd\x07e\nf\xc2\x9bg\xe2\x80\xa8h`):
- `C.UTF-8` e `en_US.UTF-8`: `a_b_c_d_e_f_g_h` (ESC, DEL, CR, BEL, LF, o CSI de 8 bits U+009B e o U+2028 viram `_`).
- `LC_ALL=C`: os de 7 bits viram `_`; U+009B e U+2028 passam crus (bytes acima de 0x7f não são `cntrl` nesse locale). Não forja linha (o `\n` some) e o caminho de ataque é o mesmo da rodada 1, nenhum realista: o nome é de uma pasta que o próprio usuário abriu, e o atalho roda no locale dele. Fica em prosa, sem achado.
- Mutante L3 aplicado à mão (volta a `[[:space:]]`): `test_nome_com_caractere_de_controle_nao_chega_cru_ao_registro` falha; restaurado, passa.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados: `python3 -m unittest tests.test_sessao_automatica.AtalhoReabreNaQueda` (9 testes, OK); `shellcheck scripts/jarvis` rc=0; CI do `ff0b3a56`: 23 sucesso, 5 pulados, nenhum vermelho ou pendente. Ausentes no ambiente (lacuna, sem instalar): `gitleaks`, `semgrep`, `zizmor`, `actionlint`, `osv-scanner`; o delta não traz segredo, dependência nem workflow.
