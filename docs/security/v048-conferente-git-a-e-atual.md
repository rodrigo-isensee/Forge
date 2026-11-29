---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-conferente-git-a-e-atual
commit: ce09e6baf0775ea0ca475bd2894301a48538cfe9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 CONFERENTE-GIT-A-E-ATUAL (E14.123), volta 1

Gatilhos: hook de conformidade (guarda do papel só de leitura afrouxada por decisão do dono, E14.115), lista de comandos do conferente lida pelo hook.

Volta por delta. A 1ª rodada (16c1f2b2, reprovada) fica no git. Delta lido: `forge-check parecer delta` de 16c1f2b2 a ce09e6ba. No domínio: `agents/conferente.md` (só a linha 21). Fora do domínio: `tests/test_conferente_estavel.py` (só o hash). Os outros arquivos do intervalo são os três pareceres da 1ª rodada. `hooks/conformidade.py` não muda (`git diff 16c1f2b2..ce09e6ba -- hooks/` vazio).

## Conferência
- A1 da 1ª rodada (hash da seção): **resolvido**. `tests/test_conferente_estavel.py:15` traz o hash novo, com o comentário que cita E14.115 e a decisão Q1 de 14/11. `test_secao_identica` passa no head.
- A2 da 1ª rodada (teto de instrução): **resolvido**. `agents/conferente.md` tem 6935 caracteres, para um teto de 6936 que não subiu. `test_nenhum_agente_passa_do_teto` passa no head.
- Texto encurtado contra o hook: `agents/conferente.md:21` diz "sem argumento, `--list`, `-r`, `-a`, `--contains`, juntos; `--show-current` só". Isso bate com `forma_de_leitura_git` (`hooks/conformidade.py:1418-1443`): `--show-current` só passa por igualdade exata da lista de argumentos, e `--list`, `-r` e `-a` só passam como palavra exata. `--contains` exige um valor que case com `VALOR_DE_CONTAINS`, e o padrão livre só vale junto de `--list`. Saíram "com padrão" e "<commit>". O texto ficou mais curto, mas não ficou mais largo que o hook. Quem ler "juntos" como opções agrupadas (`-ar`) ou passar um padrão sem `--list` recebe recusa, e nada abre escrita. Nenhuma opção de escrita (`-d/-D/-m/-M/-c/-C/-f/-u/-t`, `--set-upstream-to` e afins) aparece no texto nem é sugerida por ele.
- Testes no head: `python3 -m unittest tests.test_conferente_estavel tests.test_orcamento_instrucao tests.test_guarda_conferente` deu 43 testes, OK. Os mutantes da 1ª rodada seguem válidos, porque o código do hook não mudou.
- ci: ce09e6baf0775ea0ca475bd2894301a48538cfe9 verde

O CI acima é o run 46199311162. Passaram as suítes 1/5 a 5/5, passos, python 3.14, verificações longas, instalação, teto de pulados e catraca. Ficam de fora só `bateria (pareceres)` e o agregado `bateria`, que esperam os pareceres.

## Detalhe dos achados
Sem achado novo, e nenhum problema antigo fora do delta vira cartão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei leitura estática, `forge-check parecer delta` e os três módulos de teste. O varredor de segredos, o SAST e os linters de workflow não estão no PATH: é lacuna registrada, e não instalei nada. O delta não toca workflow, dependência nem segredo.
