---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-indice-cego
commit: c07ae05c9865e842a7fb378a2203020b434dc5a5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-25
---
# QA: v052 E900.107, limpar e varrer com marca no índice (PR 1749)

Aprovado, com três recomendações sobre o texto da recusa. Afrouxamento real: não. Comparado com a develop, o diff só acrescenta motivos para a cópia ficar; nenhuma conferência saiu e os testes existentes não mudaram.

- ci: c07ae05c9865e842a7fb378a2203020b434dc5a5 verde

Run do head com conclusão `success`. No descendente `adb29646a` (só pareceres), os checks também passaram, inclusive as dez partes da suíte e `mutação (specs do diff)`.

## Achados
- A1 (recomendado) bin/forge-copia:1185 · reproduzido: em arquivo com nome começado por `-`, o comando da recusa, seguido ao pé da letra, sai 129 e a cópia segue presa; falta `--` antes de `<arquivo>`.
- A2 (recomendado) bin/forge-copia:1185 · reproduzido: o comando não traz `-C <cópia>`; de uma subpasta falha com `Unable to mark file`, e em outro repositório com o mesmo arquivo sai 0 sem mudar a cópia.
- A3 (recomendado) bin/forge-copia:1186 · reproduzido: no sparse-checkout, `--no-skip-worktree` faz o arquivo constar apagado e a cópia passa a ficar por mudança; a recusa não diz que ali se usa `git sparse-checkout disable`.

## Perguntas do brief
1. **Entende e libera?** Sim com nome comum, com espaço, com acento, em subpasta e com apóstrofo: o nome citado na recusa, colado no comando, rodado na raiz da cópia, tira a marca. Sem mudança no arquivo, a cópia sai na chamada seguinte; editado ou apagado, passa a ficar por `mudança`, e o trabalho fica visível no `git status`. Exceções em A1 e A2.
2. **Cópia limpa sai?** Sim, clone e worktree, no `limpar` e no `varrer --apagar`; também no `--enviadas` e no `--entregues`.
3. **Sparse-checkout:** a cópia com arquivo fora do recorte passa a ficar (`--no-cone`, `cone` e índice esparso), e `git sparse-checkout disable` a libera. Recorte que não exclui nada não deixa marca e a cópia sai. Arquivo fora do recorte editado continua no disco depois do `disable`, e a cópia fica por `mudança`. A mensagem serve, com a ressalva de A3.
4. **Testes falham sem o código?** Sim, 10 dos testes dos dois módulos provam: 8 de `MarcaNoIndice` e 2 de `LimparWorktree`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Marcada `assume-unchanged` ou `skip-worktree` fica | `MarcaNoIndice` c1 a c5 | uma marca, as duas, arquivo apagado, índice dividido | passou |
| Sparse e submódulo marcado ficam | `MarcaNoIndice` c6 e c10 | config que ignora o recorte | passou |
| Falha do `ls-files` segura a cópia | `test_ls_files_que_falha_fica` | índice que não abre | passou |
| Marca posta depois do último status segura | `test_marca_posta_depois_do_ultimo_status_fica` | janela antes de apagar | passou |
| Nome que imita a marca não segura | `test_c16` | quebra de linha no nome | passou (passa também na base) |
| Cópia limpa sai | sonda de QA | clone e worktree | passou |
| `--enviadas` e `--entregues` seguram a marca | sondas de QA (o PR não traz teste) | clones: as duas marcas e uma cópia limpa | passou |

## Cenários e resultado real
Sondas só em repositórios de brinquedo, com `HOME` e pasta de cópias temporários; nenhum `limpar` ou `varrer` sobre cópia de verdade.

Testes do diff no head:

```
python3 -m unittest tests.test_forge_copia_varrer tests.test_forge_copia_limpar_worktree
Ran 112 tests in 84.682s
OK
```

Vermelho antes do verde:

```
vermelho: base=f6eebbd41eb9 head=c07ae05c9865 módulos=test_forge_copia_varrer,test_forge_copia_limpar_worktree (restrito por --modulos)
contagem: não prova (passa na base)=102; prova (asserção)=10
test_ls_files_que_falha_fica · H=ok · B=falha · prova (asserção)
test_marca_posta_depois_do_ultimo_status_fica · H=ok · B=falha · prova (asserção)
```

A contagem soma os dois módulos (112 testes); as duas linhas finais são as provas do módulo `limpar_worktree`.

Mutantes: `forge-mutante --cobertura --base f6eebbd41` lista as três linhas de guarda mudadas como cobertas por `tests/mutantes/v052-limpar-indice-cego.json`. A rodada local foi recusada por carga (`a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado`); a prova é o check `mutação (specs do diff)` do CI, verde.
