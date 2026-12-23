---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-limpar-poupa-ignorado
commit: 9886cf233e48ada1119cf321d32945f3410c3672
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049-limpar-poupa-ignorado (E1.3475, PR 1682)

## Achados
- A1 (recomendado) bin/forge-fechar:942 · igual na base: o `rev-list` não usa `--reflog`, e o commit local desfeito por `reset --hard` sai com o clone (reproduzido). O `sujeira` do forge-copia já segura esse caso. Cartão: usar `--reflog`, medindo antes quantos clones de rebase ficariam presos.
- A2 (recomendado) bin/forge-fechar:929 · igual na base: arquivo versionado mudado sob `assume-unchanged` ou `skip-worktree` não aparece no status, e o clone sai (reproduzido). Exige marca posta à mão na cópia. Cartão: segurar o clone que tem essas marcas no `ls-files -v`.

## Sondas

## Parecer
Aprovado. O código faz o que a E1.3464 pede, num comportamento só, e os dois achados já existiam na base.

- ci: 9886cf233e48ada1119cf321d32945f3410c3672 verde

O `gh pr checks 1682` foi lido com o PR ainda nesse head: suíte (10 partes), mutação das 5 specs do diff, instalação, verificações longas e catraca em `pass`. Só `bateria (espera parecer)` estava pendente.

**Afrouxamento real: não.** O conjunto de clones apagados só diminui. A mudança, o arquivo novo, o stash, o commit fora da origem, a worktree ligada e o submódulo seguem segurando, e o ignorado passa a segurar.

**Trabalho não publicado que ainda sai.** Rodei 11 sondas em ambiente temporário, no head e na base.
- Passaram a ficar, e na base saíam: `.env`, inclusive vazio ou com `status.showUntrackedFiles=no`; repositório aninhado ignorado, inclusive em branch órfã; `.forge` como link.
- Ainda saem, no head e na base: o commit só no reflog (A1) e a mudança escondida por marca do índice (A2). Nenhum é arquivo ignorado, o assunto do item; por isso não bloqueiam.
- O que está em `.forge/run/` sai por decisão técnica do pedido. O link simbólico ali dentro também sai (perde-se só o link, não o alvo); o corpo do PR pode dar a entender o contrário.
- A comparação com o HEAD é segura: o `--all` do `rev-list` inclui o HEAD, então o clone com HEAD não enviado fica por outra guarda.

**Clone publicado que nunca mais sai.** Não achei caso frequente.
- Nas cópias reais, só com leitura: de 127 pareceres em `.forge/pareceres/`, 126 têm conteúdo igual ao de um arquivo nas pastas de parecer de alguma cópia. A conta não é clone a clone nem lê o HEAD, então é indício, não prova. O outro é um review da release 0.50.4.
- Os pontos de montagem do sandbox que o `.gitignore` lista não deixaram arquivo em nenhuma cópia, e pasta ignorada vazia não prende o clone (sonda).
- O parecer publicado só a partir de outra cópia prende o clone, como o PR declara. Ele não fica em silêncio no `--limpar` do item: sai pendente, com código 3 e a leitura `--ignored`. Na faxina dos antigos fica sem aviso, como já era para os outros motivos.

**Escopo ampliado (`docs/fechamento-integrador.md`): necessário.** O passo 7 do guia descreve o critério de apagar e copia o comando de leitura, e os dois mudaram; sem a edição o guia ficaria errado. A mudança se limita a esses dois trechos. A segunda spec vem do teto de 8 mutantes por arquivo.

**As 3 specs antigas mantêm guarda e teste.** Em `v0474-mp6-disco-2.json`, `v048-fechar-git-neutro-3.json` e `v048-limpeza-mp6.json` mudaram só os textos `de` e `para`; as guardas e as listas de testes são as mesmas, e o `para` ainda desliga a mesma condição. Os três jobs de mutação passaram no CI. Conferi também os 850 mutantes do repositório que apontam para `bin/forge-fechar`: cada `de` ocorre uma única vez no arquivo.

**Conferido à mão:** `tests.test_fechar_limpar_clone` com 27 testes verdes; `shellcheck` 0.11.0 sem aviso em `bin/forge-fechar`; tamanho dentro do teto.
