---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p3-uso
commit: 9966198c6bc5ff9d9e48bfa733deb6582cb2a015
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 BP15 P3, eventos de uso permitidos e proibidos no modelo de projeto (E14.1184, PR 1116)

- ci: 9966198c6bc5ff9d9e48bfa733deb6582cb2a015 verde

`gh pr checks 1116` no head: tudo verde (suíte 10 partes, python 3.14, instalação, pareceres, catraca conferência); só `bateria (espera parecer)` pendente, que espera este parecer.

## Critério → teste → resultado
Sem especificação de UX; as obrigações são as do diff (E14.1159): seis campos permitidos, lista de proibidos com IP, e-mail, identificador de usuário, hash de identificador e corpo de requisição, linha de leitura do review, skill sem crescer.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Seis campos permitidos, na ordem | `test_permitidos_tem_os_seis_campos` | lista exata (sobra ou falta de campo) | passou |
| Proibidos cobrem ao menos os cinco do desenho | `test_proibidos_contem_o_minimo` | mínimo de 5 itens e cada termo | passou |
| Nenhum proibido aparece entre os permitidos | `test_nenhum_proibido_vira_permitido` | fronteira permitido/proibido | passou |
| Linha de leitura em `praticas.md`, tipo leitura | `test_praticas_tem_a_linha_de_leitura_apontando_para_o_modelo` | linha única, última coluna | passou |
| Skill aponta para o modelo sem crescer | `test_skill_aponta_para_o_modelo_sem_crescer` | teto 1662 caracteres (hoje 1657; base 1662) | passou |

Conferido no `uso.md`: a seção proibidos lista nome, e-mail, telefone, documento, endereço; IP; identificador de usuário, sessão ou dispositivo; hash de identificador; corpo de requisição e texto digitado; localização, user agent; segredo. Cobre os cinco exigidos. `duracao` em faixa, `dia` sem hora: sem campo de identificação entre os permitidos. `bin/forge-testes` inclui `test_modelo_uso` em CONTEUDO (o teste roda nas cópias publicadas).

## Cenários e resultado real
Local: `python3 -m unittest tests.test_modelo_uso` → `Ran 5 tests ... OK`.

Vermelho antes do verde (`bin/forge-testes --vermelho e38e7371b5ff4b49bbc3a22b81b020fc1ad41a61 --modulos test_modelo_uso`), saída 0 implícita, os 5 provam:
```
vermelho: base=e38e7371b5ff head=9966198c6bc5 módulos=test_modelo_uso (restrito por --modulos)
tests.test_modelo_uso.ModeloUso.test_nenhum_proibido_vira_permitido · H=ok · B=erro · prova (API ausente)
tests.test_modelo_uso.ModeloUso.test_permitidos_tem_os_seis_campos · H=ok · B=erro · prova (API ausente)
tests.test_modelo_uso.ModeloUso.test_praticas_tem_a_linha_de_leitura_apontando_para_o_modelo · H=ok · B=falha · prova (asserção)
tests.test_modelo_uso.ModeloUso.test_proibidos_contem_o_minimo · H=ok · B=erro · prova (API ausente)
tests.test_modelo_uso.ModeloUso.test_skill_aponta_para_o_modelo_sem_crescer · H=ok · B=falha · prova (asserção)
contagem: prova (API ausente)=3; prova (asserção)=2
```
Log: `/root/.forge-contrib/wt/v048-bp15-p3-uso-qa-testes.log`.

Mutação: o diff não muda regra de código em `bin/`, `hooks/` nem `.githooks/` (só a lista CONTEUDO), logo não é pedido de controle e não há spec de mutantes. Os testes leem texto; a prova de que pegam é o vermelho acima.

Nota: `forge-check proximo --etapa E14.1184` recusa a etapa de 4 dígitos (defeito conhecido, sem efeito no veredito).
