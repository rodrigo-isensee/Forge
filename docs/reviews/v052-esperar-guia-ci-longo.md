---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-guia-ci-longo
commit: c045c919d070575858e8681d986a623823caf1ed
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052-esperar-guia-ci-longo (PR 1782, E900.317)

- ci: c045c919d070575858e8681d986a623823caf1ed verde

afrouxamento real: não. Comparado com a develop b1176a7f2, só mudam o texto da skill, um teste, a spec de mutantes e o fragmento. Nenhum hook, regra com ID, workflow ou item de `tests/config.json` muda, e o trecho da regra 5 protegido ali segue no lugar.

## Achados
- A1 (recomendado) skills/briefs-e-conferencia/autor-ate-o-merge.md:7 · Ainda manda seguir "no laço sem teto da regra 6 da skill `esperar-estado`", que agora é o `forge-vigiar-ci`. O leitor chega à regra certa pelo número, mas o nome ficou antigo. Trocar por "no `forge-vigiar-ci` da regra 6".

## Sondas

## Parecer
Aprovado. A regra 6 passa a mandar a ferramenta que o anexo `envio-longo.md` já descrevia, e nenhum achado devolve a entrega.

**A regra 6 manda uma forma que funciona e tem teto?**
- Funciona: `forge-vigiar-ci` está no PATH com o plugin ativo e aceita o número do PR. O teste novo roda o `main` do script com o PR sem check e compara a frase e o número com a regra.
- O teto existe só no PR sem check do CI: 20 leituras seguidas, cerca de 10 min. Com um check do CI na lista, a espera segue sem teto, por desenho e como está escrito em `envio-longo.md`. O laço antigo também não tinha teto nesse caso e parava no PR sem check (4 leituras). A mudança troca a ferramenta e dá o passo seguinte; não põe teto na espera do CI que já começou.
- O subagente continua fora: a frase dele não mudou.

**As sete frases encurtadas perderam alguma regra?** Não.

| Frase | O que saiu | Onde continua |
|---|---|---|
| Regra 5 | "lendo o arquivo" | "o `desde` gravado nele" só se obtém lendo; a proibição do `kill -0` ficou inteira |
| Linha do `123` | "número do" | sentido igual |
| `fim=MERGED` | "siga para a" | sentido igual |
| `fim=CLOSED` | "por conta própria" virou "sozinho" | sentido igual |
| Lançar o envio | "trocando ... pelo" | sentido igual |
| Esperar o log | "com o" | sentido igual |
| `fim=teto` do envio | "(código 1)" e "sem encerrar o turno" | regra 2 (código 1) e regra 4 (nunca encerrar o turno) |

**O `fim=teto` e o `fim=erro` dizem o que fazer?** Sim.
- `fim=teto` do PR: repetir até 20 vezes e relatar os pendentes; a linha não mudou. No envio: repetir, com o ponteiro para a regra 4.
- `fim=erro` do laço: relatar; a linha não mudou.
- `fim=erro: nenhum check depois de 20 leituras`, do vigia: o CI não nasceu, ver `gh run list --branch <branch>` e relançar. As outras saídas do vigia estão em `envio-longo.md`, que a regra cita.

Testes: os três casos novos cobrem o comando, a ausência de "laço sem teto" (com mínimo de seis regras lidas) e a saída com o passo seguinte. O número vem do script, então mudar o teto lá derruba o teste.

## Provas
- CI do head revisado (run 51856151463): suíte em 10 partes, teto de pulados, instalação, verificações longas, mutação da spec do PR e catraca em pass; pendente só `bateria (espera parecer)`.
- Rodado aqui: `python3 -m unittest tests.test_esperar_estado_ci_longo tests.test_esperar_estado tests.test_vigia_guia` (36 testes, OK).
- Não rodado aqui: a suíte e a mutação (só no CI), o vigia contra um PR real e o `forge-check pr --previo` (não cumprido, por ordem).
