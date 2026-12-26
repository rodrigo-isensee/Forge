---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-estado-espera
commit: f0a7d68d29079bb9954791390ccaef4d23c8f4ad
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052-esperar-estado-espera (PR 1733, E900.37)

- ci: f0a7d68d29079bb9954791390ccaef4d23c8f4ad verde

afrouxamento real: não. A skill só lê o PR. Nenhum hook, regra com ID, workflow ou item de `tests/config.json` muda, e o check exigido segue barrando no servidor. As explicações que saíram da `SKILL.md` estão em `envio-longo.md`.

## Achados
- A1 (recomendado) skills/esperar-estado/SKILL.md:22 · `bateria` e `bateria (pareceres)` pendentes são jobs rodando, não espera: no `ci.yml` a espera tem nome próprio. Com o parecer já dado e o resto verde, o laço sai `checks:3` em vez de aguardar o resultado. Tirar os dois do padrão, aqui e em `envio-longo.md:63`.
- A2 (recomendado) skills/esperar-estado/SKILL.md:22 · Lista só com linhas `skipping` sai `checks:0`, embora nenhum teste tenha concluído (o laço anterior também saía). Sem check concluído, tratar como pendente, como já se faz com a lista só de espera. Não visto num PR real.

## Sondas

## Parecer
Aprovado. O laço passa a decidir pelas linhas, o que corrige os dois erros do cartão, e nenhum achado é defeito que devolva a entrega.

O laço decide certo nos três casos?
- **Pendente de verdade:** sim. Segura o laço, com ou sem falha ao lado e com ou sem linha de espera.
- **Só espera de parecer ou rótulo:** sim. Os nomes que o `espera.yml` grava dão `checks:3`; com falha, `checks:1`. A ressalva é o A1: o padrão inclui dois nomes que não são espera.
- **Terminado:** sim. Verde dá 0; falha ou cancelado dá 1; erro do `gh` sem lista dá 1.
- **PR recém-aberto:** sim para a lista vazia e para a lista só com espera. A ressalva é o A2.
- **Nome de check novo:** sim, pelo lado seguro. Teste novo segura o laço; nome de espera novo também segura, até o prazo, e pede incluir o nome no padrão.

Sobre o A1: o job de pareceres dura cerca de um minuto e o agregador, menos de dois nos runs lidos. O efeito é um relato adiantado ("falta parecer ou rótulo"), não uma integração indevida.

Sobre o vão entre etapas do CI (A2 do parecer de segurança): concordo com a recomendação. Em 14 runs recentes, os 12 de primeira tentativa tinham outro job rodando quando os passos baratos terminaram, então o vão ficou coberto; os outros 2 são reexecuções e não servem de medida.

O programa do `awk` é idêntico nos dois arquivos, e os testes rodam os dois laços. O `gh` falso passou a imprimir as colunas por tabulação, como o real.

## Provas
- CI do head revisado: suíte (10 partes), teto de pulados, instalação, verificações longas, mutação da spec do PR e catraca em success; o agregador saiu com o nome de espera do parecer.
- Rodado aqui: `python3 -m unittest tests.test_esperar_estado` (25 testes, OK) e 13 listas de checks montadas à mão contra o `awk` dos dois arquivos.
- Não rodado aqui: a suíte e a mutação (só no CI) e o `forge-check pr --previo` (não cumprido, por ordem).
