---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-h10-horas-por-entrega
commit: 7da0411d0db5a3d7f06da8ed42aa91853203d80b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 H10, horas de uma entrega grande em partes (PR 1494, E1.2236, volta 1)

- ci: 7da0411d0db5a3d7f06da8ed42aa91853203d80b verde
`gh pr checks 1494` no head: todos concluídos e verdes (suíte em 10 partes, instalação, teto de pulados, mutação das duas specs do diff, catraca e conferência); só `bateria (espera parecer)` pendente, que espera este parecer.

## Escopo testado
Volta 1, só o delta `122a0aac..7da0411d`: a guarda nova de parte fora de 1..9 e a de parte só com a chegada em `bin/forge_voltas.py`, os testes S1 e S2, o caso 8 reescrito, a spec nova e o ajuste da spec antiga. O resto do PR segue valendo pelo parecer anterior (122a0aac, aprovado).

## O achado anterior
- A1 (recomendado, `-p0` e `-p10` sem teste, do parecer anterior): fechado. A guarda nova (`bin/forge_voltas.py:177-179`) derruba todos os campos com `nao-medido:parte-fora-do-padrao:<ID>` e o teste S1 fixa `ENT-P10`, `ENT-P0` e `ENT-P01`. Trocar `[1-9]` por `[0-9]` no padrão de parte agora cai.

## Critério → teste → resultado (delta)
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 anterior e sonda S1 da segurança: parte fora de 1..9 não some em silêncio | test_s1 (três subcasos) | `-p10`, `-p0`, `-p01` | passou; vermelho na base |
| Sonda S2 da segurança: parte só com a chegada não soma esforço 0 | test_s2 | parte com um único movimento | passou; vermelho na base |
| Caso 8 do desenho: início igual ao fim derruba parede e esforço | test_8 (novo nome) | `sem-intervalo` na parede e `sem-tempo-ativo:ENT-P1` no esforço, o autor segue 0 | passou; vermelho na base |
| Casamento exato (caso 4) com a guarda nova | test_4 | `ENT-EXTRA`, `ENTX-P1` e `ENT-P1X` não são cara de parte | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 122a0aac866982044fe94bf9cac7d09e28508222 --modulos test_voltas_entrega`, saída resumida:
```
vermelho: base=122a0aac8669 head=7da0411d0db5 módulos=test_voltas_entrega (restrito por --modulos)
revertidos à base: bin/forge_voltas.py, docs/qa/..., docs/reviews/..., docs/security/...
...test_8_inicio_igual_ao_fim_derruba_a_parede_e_o_esforco · H=ok · B=falha · prova (asserção)
...test_s1_parte_fora_de_1_a_9_derruba_todos_os_campos · H=ok · B=falha · prova (asserção)
...test_s2_parte_so_com_a_chegada_derruba_o_esforco · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=12; prova (asserção)=3
```
Os três testes novos ou mudados caem na base por asserção de valor e passam no head; os 12 que passam na base são os anteriores, sem mudança de obrigação. À mão, o módulo `tests.test_voltas_entrega` pelo unittest (sem `-I`): 15 testes, OK.

## Mutantes
`bin/forge-mutante --base 122a0aac866982044fe94bf9cac7d09e28508222 tests/mutantes/v049-h10-horas-por-entrega.json tests/mutantes/v049-h10-horas-por-entrega-2.json` (a primeira tentativa recusou por carga, a máquina estava acima do teto; repeti com folga: load1/nproc 0,00), e a rodada sem `--base`, mesma saída: `rev=7da0411d0db5`, 21 mutantes, 21 mortos, nenhum sobrevivente. A linha `base=` da rodada com base:
```
base=122a0aac866982044fe94bf9cac7d09e28508222 mb=122a0aac866982044fe94bf9cac7d09e28508222 rev=7da0411d0db5a3d7f06da8ed42aa91853203d80b
```
A spec nova, por guarda (todos mortos, por falha de asserção):
- `bin/forge_voltas.py:177`, padrão de cara de parte `[0-9]+` trocado por `[1-9]`: morreu (teste S1).
- `bin/forge_voltas.py:178`, condição "cara de parte que o padrão recusa" invertida: morreu (S1).
- `bin/forge_voltas.py:178`, `fullmatch` trocado por `match` (prefixo no lugar de ID inteiro): morreu (test_4).
- `bin/forge_voltas.py:179`, guarda de parte fora do padrão desligada: morreu (S1).
- `bin/forge_voltas.py:194`, `len(cortada) > 1` virado `> 0` (parte só com a chegada volta a somar 0): morreu (S2 e test_8).
A spec antiga mudou só o teste declarado da guarda do início igual ao fim (nome novo do caso 8): morreu. As duas mortes por erro da spec antiga (linhas 183 e 198) já foram julgadas no parecer anterior (defeito do mutante, refeitas à mão) e seguem iguais.

Conferência da lista contra o diff: `bin/forge-mutante --cobertura --base 122a0aac866982044fe94bf9cac7d09e28508222` lista as linhas 178, 179 e 194 como cobertas pela spec nova (a 177 é a do padrão, coberta pela troca acima) e só aponta a spec antiga como editada; nenhuma linha de guarda do delta sem mutante.

Dois mutantes extras à mão, em cópia descartável: `len(cortada) > 2` (cai em 4 testes) e a mensagem sem o ID da parte (cai em 3). Nenhum sobreviveu.

## Janela de carga
Cgroup sem `cpu.pressure`; `cpu.stat` no início: usage_usec 121521323248; no fim: usage_usec 121730453253. A rodada dos mutantes que valeu rodou com a máquina com folga (load1/nproc 0,00, 11,9 GB livres).

## Cenários e resultado real
Função pura, sem tela, API nem permissão: acessibilidade e permissão não se aplicam. Os nao-medido novos têm prova cada um: `parte-fora-do-padrao:<ID>` no teste S1 e `sem-tempo-ativo:<ID>` no S2 e no caso 8; nenhum devolve 0 no lugar de dado ausente. A suíte inteira ficou no CI do head, não rerrodada.
