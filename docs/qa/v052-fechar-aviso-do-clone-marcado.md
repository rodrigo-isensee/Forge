---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-aviso-do-clone-marcado
commit: 9742c55ef0069d7e729c8f0a6746a5b603123cdd
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052, aviso do clone marcado (E900.272, PR 1773)

- ci: 9742c55ef0069d7e729c8f0a6746a5b603123cdd verde

Run do head de código, terminada antes dos pareceres: suíte (10 partes), instalação, verificações longas, catraca, teto de pulados e `mutação (specs do diff)` em pass. Pendentes naquela leitura: só `bateria (espera parecer)` e `catraca (conferência)`.

Afrouxamento real: não. Contra a develop, muda o texto do aviso e o comando pendente, e `marcado` só escolhe entre os dois. A condição que apaga o clone e o código de saída são os mesmos; a develop não mexeu em `bin/forge-fechar` nem no teste do diff desde a base.

## Achados
- A1 (recomendado) bin/forge-fechar:1089 · clone com marca e commit não enviado (árvore limpa) recebe só o `ls-files -v`; o `status --short --branch`, que mostraria o commit à frente, sai do comando pendente. O clone fica e o aviso genérico cita o commit. Sugestão: imprimir os dois comandos.
- A2 (recomendado) changelog.d/v052-fechar-aviso-do-clone-marcado.md:2 · índice corrompido não chega ao `ls-files`: o `status` falha antes, e o comando pendente segue o `status`, que mostra `index file corrupt`. O fragmento promete `ls-files -v` para índice ilegível; só vale quando apenas o `ls-files` falha.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O comando pendente, copiado e rodado, mostra a marca | `test_comando_pendente_da_pasta_com_espaco_mostra_a_marca` e sonda | espaço, acento, aspas, `$` e `;`, nos locales C e C.UTF-8 | passou |
| Clone sem marca segue com o `status` | `test_mudanca_comum_depois_do_clone_marcado_segue_com_o_status` e sondas | marcado antes e depois do comum; marca com arquivo novo | passou |
| Índice ilegível | `test_indice_que_nao_se_le_fica` (só o `ls-files` falha) e sonda com índice corrompido | falha do `ls-files`; índice inteiro corrompido | passou, com A2 |
| Os testes novos caem sem a mudança | `forge-testes --vermelho` | base 1fe388be | passou |

## Sondas e resultado real
Repositórios descartáveis do próprio ambiente de teste (HOME temporário, git e gh falsos); nada rodou sobre os clones de verdade.

- Pasta com acento e espaço, locale C: o comando sai na forma `$'...'` com os bytes escapados; rodado no bash, saída 0 e linha `S a`. Em C.UTF-8, sai com o acento legível e o mesmo resultado. Pasta com aspas simples, `$` e `;`: idem.
- Dois clones, um comum e um marcado: o comum recebe `status` (mostra ` M a`), o marcado recebe `ls-files -v` (mostra `h a`).
- Marca e arquivo novo: comando `status`, que mostra `?? novo`; a marca não é citada, como antes da mudança.
- Índice corrompido seguido de clone limpo: o primeiro fica com o comando `status` (saída 128, `index file corrupt`); o segundo é apagado.
- Marca e commit não enviado: comando `ls-files -v` sozinho (A1).

## Vermelho antes do verde
```
vermelho: base=1fe388be065f head=9742c55ef006 módulos=test_fechar_limpar_clone (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-aviso-do-clone-marcado.md
mantidos no HEAD: tests/mutantes/v052-fechar-aviso-do-clone-marcado.json, tests/test_fechar_limpar_clone.py
```
Sete testes com `H=ok · B=falha · prova (asserção)`: os dois novos, os de marca no índice (todas as formas, arquivo apagado ou igual, índice dividido, sparse checkout) e o do índice que não se lê. Os demais do módulo passam nas duas cópias.

## Mutantes
- A lista cobre as linhas de guarda do diff (`forge-mutante --cobertura --base 1fe388be`); sem mutante, só a declaração `local` e um `fi`.
- A rodada local não executou: três tentativas recusadas pelo semáforo por CPU estrangulada no cgroup. A prova de mutação é o check `mutação (specs do diff)` do head, em pass; li a conclusão, não a saída.

## Acessibilidade e permissões
Não se aplica: a mudança é texto de terminal e não altera permissão.
