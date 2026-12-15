---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-placar-duracao
commit: 9a42eae638636fa70317c0cc2cc2d2aa75ae532b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (PR 1499, duração por spec no placar de mutação, E1.2321)

## Gatilhos
Gatilhos: classe C (sensível da catraca: bin/forge-testes, scripts/placar-mutacao.py); todo PR fora da promoção exige o parecer (forge-check classe).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que li, no diff `develop...9a42eae6` (6 arquivos, só `scripts/`, `bin/forge-testes`, `tests/` e o fragmento do changelog):

- **Saída nova sem dado de terceiro:** `scripts/placar-mutacao.py:141` e `:154` escrevem no stderr só o nome da spec e inteiros. O nome chega filtrado por `scripts/placar-mutacao.py:58` (nome fixo da pasta, caracteres restritos, sem link simbólico); nome com quebra de linha ou eco do stderr do executor não forja linha `duracao:` (teste `test_stderr_so_traz_spec_aceita_e_inteiros` em `tests/test_placar_duracao.py`). O stdout, que o fluxo da release lê, fica igual (`test_stdout_igual_ao_de_antes`).
- **Sem superfície nova:** nenhum subprocesso, variável de ambiente, arquivo escrito, rede nem dependência nova; só `math` e `time` da biblioteca padrão. O relógio é o monotônico (`:135`, `:138`), com piso em zero; o rc segue 0 (placar, não portão), então a linha nova não muda decisão de nenhuma catraca.
- **Mapa de testes:** `bin/forge-testes:236` só acrescenta um módulo à lista dirigida de `bin/forge-mutante`; amplia a seleção, não afrouxa.
- **Testes:** subprocesso com `-I`, ambiente limpo (sem config git global nem do sistema, HOME inexistente) e executor falso numa pasta temporária; nada roda fora do diretório temporário.
- **Mutantes:** `tests/mutantes/v049-placar-duracao.json` guarda o relógio monotônico, o piso, o arredondamento, a linha do total, o canal stderr e a marca da recusa; o job "mutação (specs do diff)" do run 49534908305 no head revisado passou.

Rodado nesta cópia (código de `scripts/`, `bin/` e `tests/` idêntico ao do 9a42eae6, conferido por `git diff --quiet`): `python3 -m unittest tests.test_placar_duracao tests.test_placar_recusa_folga`, 15 testes OK. A suíte inteira, pelo CI do head.

- ci: 9a42eae638636fa70317c0cc2cc2d2aa75ae532b verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff e os testes do item. Lacuna: a ferramenta de varredura de segredos e as de análise estática e de workflow não estão no PATH desta estação (não instaladas, `R-CUSTO`); o diff não toca workflow nem configuração com credencial.
