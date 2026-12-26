---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-comando-sugerido-protegido
commit: c53296a45848a91a2a6e6f423559f4faeb40ed88
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052, comando de conferência sugerido pela limpeza (E900.386, PR 1791)

Aprovado. Os comandos impressos funcionam ao ser colados e a decisão de apagar ou manter a cópia não mudou. Ficam duas ressalvas sobre o que a pessoa enxerga, cada uma para cartão.

- ci: c53296a45848a91a2a6e6f423559f4faeb40ed88 verde

Check-runs do head de código terminados em sucesso, com as 10 partes da suíte e a mutação das três specs do diff; só os passos de push na develop e a cobertura informativa saem em `skipped`.

## Achados

- A1 (recomendado) bin/forge-fechar:964 · em cópia com submódulo, o `status` impresso deixou de mostrar mudança não commitada dentro dele (antes saía `m sub`) e o texto não avisa; quem confere pode achar a cópia limpa e apagá-la.
- A2 (recomendado) bin/forge-fechar:961 · com filtro, o texto não diz em linguagem comum o que conferir nem o passo seguinte; a lista traz só nomes, mistura o filtro global e a pessoa não vê o que mudou na cópia.

## Por que A1 não bloqueia
A limitação é do corte aceito para esta etapa e está registrada no estudo que o precedeu; a limpeza continua mantendo a cópia. O que falta é a frase ao usuário. Sugestão para o cartão: uma linha de comentário junto do comando dizendo que mudança dentro de submódulo não aparece.

## Perguntas do brief
1. **O comando colado funciona numa cópia sã e mostra o necessário?** Funciona nas formas `status`, `ls-files -v` e `remote -v`, inclusive em pasta com espaço e acento. O `status` mostrou alterado, novo e ignorado, igual à develop; o `ls-files -v` mostrou a marca; o `remote -v`, o endereço. Exceção: A1.
2. **Com filtro na config da cópia, o texto explica a troca para quem não programa?** Em parte. Diz que o `status` rodaria o filtro, mas não o que olhar depois (A2). O comando em si funciona e não altera a cópia.
3. **A decisão de ficar ou apagar segue igual?** Sim. O diff de `bin/forge-fechar` só muda o texto impresso, e a escolha do texto apenas lê a config. Nos três cenários de brinquedo, base e head deram a mesma saída (código 3, clone pendente). As classes de teste de apagar e manter passam.

## Há afrouxamento real?
**afrouxamento real: não.** Nenhuma recusa saiu em relação à develop. As asserções trocadas em `tests/test_forge_fechar.py` e nas duas specs anteriores acompanham a forma nova do comando. A1 é perda de informação na conferência manual, não afrouxamento de controle.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Comando colado não roda programa da config da cópia (E900.295) | `ComandoSugeridoProtegido` e `ComandoSugeridoSemMergeProtegido` | terminal real, config direta e por inclusão, clone parcial | passou |
| Filtro da cópia troca o `status` pela leitura dos nomes | testes de filtro das duas classes | filtro da cópia contra filtro só do usuário | passou |
| Comandos saem com a mesma forma | `test_todo_comando_sai_com_o_mesmo_prefixo` | os quatro pontos da limpeza | passou |
| Apagar ou manter não muda | `LimparCloneNaoListado`, `LimparClones`, `LimparSemMerge` | limpo, sujo, marcado, outro origin | passou |
| Comando mostra o que a pessoa precisa (brief) | sonda em brinquedo, base contra head | submódulo, filtro, pasta com espaço | ressalvas A1 e A2 |

## Cenários e resultado real
- `python3 -m unittest tests.test_fechar_limpar_clone tests.test_forge_fechar.LimparClones tests.test_forge_fechar.LimparSemMerge`: `Ran 78 tests in 196.781s`, `OK`.
- Sonda em repositório de brinquedo (HOME temporário, git e gh falsos dos testes), comandos colados por `bash -c` com terminal.
- `bin/forge-mutante --cobertura --base 23bf5d31`: as cinco linhas que ele lista saem `coberta` (1051, 1091, 1103, 1106 e 1363). Os mutantes rodaram no CI, nas três specs do diff, todas em sucesso.

## Vermelho antes do verde
`bin/forge-testes --vermelho 23bf5d31c30265c40ffcc7d10979429098ecb6a3 --modulos test_fechar_limpar_clone`, `rc=0`:

```
vermelho: base=23bf5d31c302 head=d5c1a9f6e7fd módulos=test_fechar_limpar_clone (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-comando-sugerido-protegido.md, docs/security/v052-fechar-comando-sugerido-protegido.md
contagem: não prova (passa na base)=13; prova (asserção)=35
```

Os testes das classes `ComandoSugeridoProtegido` e `ComandoSugeridoSemMergeProtegido` falham na base por asserção e passam no head. O head da rodada é o de código mais um parecer.
