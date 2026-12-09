---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pendentes-forge-dono
commit: d6dbf6c0d5f609a8be7ee6a150dd024b91ad92d3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (pendentes de bin/forge_dono.py, PR 1333)

Etapa E1.1031, head d6dbf6c0, base d5f4827e.

## Gatilhos
Gatilhos: controle do Forge (specs de mutante e catraca de pendentes, classe T, sem guarda nova)

## Escopo lido
Diff inteiro da base ao head: `tests/mutantes/v0441-o4-resposta.json` (duas specs), `tests/mutantes/v0441-review-3.json` (uma spec), `tests/fixtures/mutantes-pendentes.txt` (3 linhas a menos, 26 para 23) e o fragmento `changelog.d/v049-pendentes-forge-dono.md`. `bin/forge_dono.py` não muda.

## Verificação
- Cada trecho `de` novo aparece exatamente uma vez em `bin/forge_dono.py`, nas linhas 347 (última pergunta), 352 (resposta ambígua) e 112 (marca sem acento); o `para` só inverte a condição, como na spec antiga: a guarda mutada é a mesma, só a âncora ficou única.
- Os três mutantes, aplicados numa cópia descartável com o teste declarado de cada um, morrem: `test_codigos_curtos_viram_as_opcoes_da_pergunta` (1 falha), `test_ambigua_volta_como_pergunta` (2 falhas), `test_palavra_solta_so_escolhe_a_marcada_reversivel` (5 falhas). Sem mutação, os três testes passam.
- A catraca só encolhe: `tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` passa no head; nenhuma linha entra em `tests/fixtures/mutantes-pendentes.txt`.
- CI do head d6dbf6c0: todos os checks verdes (suíte 10/10, bateria, catraca, instalação, teto de pulados); só `bateria (espera parecer)` aguarda os pareceres, que é o próprio portão.

Sem caminho de ataque: a mudança só torna verificável o que já estava declarado e reduz a lista de exceções da catraca; nada afrouxa controle.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. O executor de mutantes da fábrica recusou rodar pela carga da máquina (semáforo); a morte dos mutantes foi provada pela aplicação manual do `de`/`para` de cada spec numa cópia descartável, com o teste declarado.
