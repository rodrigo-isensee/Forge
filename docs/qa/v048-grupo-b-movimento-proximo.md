---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-b-movimento-proximo
commit: 7e686a1f87ea44f78764810469510399c4960c0b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: grupo B, volta 2, só o delta c43227bc..7e686a1f (E14.1456)

- ci: 7e686a1f87ea44f78764810469510399c4960c0b verde

`gh pr checks 1136` no head: todos os checks verdes (suíte 1/10 a 10/10, instalação, teto de pulados, `catraca (conferência)`, `bateria (pareceres)`); os `skipping` são só os do push na develop. A `bateria` espera o parecer.

## Delta lido
Dois arquivos: `docs/regras/R-DECISAO.md` (frase do painel reordenada, "Sem segredo, um comando, um efeito;" em minúsculas) e `tests/test_sobreposicao_quadro.py` (sonda S1 `test_painel_do_dono_mantem_um_comando_um_efeito`).

## Delta reteste
| Mudança do delta | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 anterior: invariante "um comando, um efeito" em minúsculas | `test_forge.RegrasInviolaveis.test_trechos_obrigatorios` | trecho protegido de `tests/config.json:734` | passou no head |
| Sonda S1 na seção do painel | `test_sobreposicao_quadro.RegrasEmTexto.test_painel_do_dono_mantem_um_comando_um_efeito` | trecho dentro da seção "Complemento: painel", não em outro ponto do arquivo | passou no head |

Vermelho antes do verde: `bin/forge-testes --vermelho e59685db --modulos tests.test_sobreposicao_quadro` (base com o texto antigo "Um comando"): `contagem: não prova (passa na base)=89; prova (asserção)=1`, rc=0. O único que prova é a sonda S1, o único teste novo do módulo; nenhum cai no head.

Mutação: o delta não muda código de guarda (texto de regra e um teste); sem mutante aplicável.
