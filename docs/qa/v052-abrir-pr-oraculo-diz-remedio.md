---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-oraculo-diz-remedio
commit: af52980ca8bebca71711370fadc46f0fb59178cb
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: v052 E900.445 (PR 1809, a falta por teste de oráculo diz o remédio)

Aprovado, sem achado.

Afrouxamento real: não. Contra a develop, o diff de código só acrescenta texto ao fim da falta do oráculo. O conjunto de arquivos aceitos, o conjunto de faltas e a ordem delas não mudam.

A frase basta para quem não leu o código: sim. A linha inteira diz o arquivo, onde ele falta (a linha `arquivos:` do brief), de quem ele é (do portão) e como entra (declarado no brief).

- ci: af52980ca8bebca71711370fadc46f0fb59178cb verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A falta do oráculo diz o remédio | `test_oraculo_fora_do_brief_e_falta_e_outro_teste_nao`, `test_oraculo_fora_da_linha_sai_1_sem_gh`; sonda | nome mínimo, acento, espaço, crase | passou |
| Teste comum sai sem o texto do oráculo | sonda: teste comum presente é aceito; removido sai só com a falta | nome parecido (`test_oraculos.py`) | passou |
| Arquivo removido | `test_teste_removido_fora_do_brief_e_falta`; sonda | teste comum removido sem o texto; oráculo removido com o texto | passou |
| Nome escondido sai sem o texto | sonda com caractere de inversão de direção no nome | formato invisível | passou: sai só a falta de renomear |
| Fora de `tests/` ou fora do formato sai sem o texto | `test_sonda_s1_do_review`; sonda | subpasta, outra extensão, outra pasta, maiúscula | passou |
| Oráculo declarado ou de patch do dono não gera falta | `test_oraculo_declarado_no_brief_passa`; sonda | isenção | passou |

## Cenários e resultado real
- Módulo `test_forge_abrir_pr` no head: 77 testes, OK.
- Sonda direta na função que monta as faltas, em script no rascunho, com os nomes da tabela: todos como o esperado. O nome com crase sai escapado e mantém o texto.
- CI do head de código `af52980ca8bebca71711370fadc46f0fb59178cb` (check-runs do commit): suíte nas 10 partes, `bateria (python 3.14)`, `bateria (verificações longas)`, instalação, `catraca` e mutação da spec do diff concluídos com sucesso.
- Simulação de merge com a develop `fa77f4ce556b7a2ccfbcb5fc84dc6878fa6bb3af`: sem conflito.

### Vermelho antes do verde
`bin/forge-testes --vermelho d0779cab2dc2930acc5c350482a821023d160671 --modulos test_forge_abrir_pr`, saída 0 (o head da cópia, 5832785e5, só difere do head de código pelos pareceres):

```
vermelho: base=d0779cab2dc2 head=5832785e5f2e módulos=test_forge_abrir_pr (restrito por --modulos)
mantidos no HEAD: tests/mutantes/v052-abrir-pr-oraculo-diz-remedio.json, tests/test_forge_abrir_pr.py
tests.test_forge_abrir_pr.ArquivosDoBrief.test_oraculo_fora_da_linha_sai_1_sem_gh · H=ok · B=falha · prova (asserção)
tests.test_forge_abrir_pr.ForaDoBriefDireto.test_oraculo_fora_do_brief_e_falta_e_outro_teste_nao · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=75; prova (asserção)=2
```

### Mutação
- A spec `tests/mutantes/v052-abrir-pr-oraculo-diz-remedio.json` cobre as duas linhas de guarda mudadas (o texto na falta e a condição que o escolhe).
- `bin/forge-mutante --cobertura` contra a base: a condição nova de `bin/forge-abrir-pr:208` sai coberta.
- Rodada local recusada por carga (CPU estrangulada no cgroup, saída 2, nada executado). Vale o check de mutação da spec no CI do head de código, verde.

## Permissões e acessibilidade
Não se aplicam: a mudança é o texto de uma linha de falta no terminal, sem tela.
