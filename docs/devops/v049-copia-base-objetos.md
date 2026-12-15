---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-base-objetos
commit: 7b3df60152aee0d93b91992b1abb006b256b2a7e
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-14
---
# Review de devops: v049 (PR 1487, corte C1 do COPIA-LEVE-DISCO, E1.2168, volta 1)

- ci: 7b3df60152aee0d93b91992b1abb006b256b2a7e verde

## Achados
- A1 (recomendado) bin/forge-copia:837 · com gc.auto 0 e sem prune, cada fetch só soma pacotes e refs de branch reescrita seguem alcançáveis pelos objetos antigos: a base cresce sem limite. Falta um repack seguro (sem prune) e um limite de tamanho no atalho. Cartão depois do merge.

## Detalhes
Aprovado. Revalidação só do delta desde 1f754584 (`bin/forge-copia` e testes/mutantes; nada em `.github/`, Dockerfile, compose ou IaC). O achado de segurança da volta 1 (objeto falso vindo do principal pelo `--reference`) e o antigo A1 de devops (allowWrite incompleto) ficam resolvidos; o antigo A2 segue, agora como A1.

- Conferência do `.novo` (`conferir`, `bin/forge-copia:828-840`): antes do rename, recusa alternates (a base não pode depender de outro repositório) e roda `fsck --full --no-dangling` por `git_fora`, que tem o mesmo ambiente positivo e o mesmo teto de tempo do clone; só então grava `forge.conferida`. Falha ou teto: rc diferente de zero, `.novo` removido (`shutil.rmtree`) e a base de antes intacta, sem efeito em rede nem custo. A base sem a marca passa pelo fsck antes do fetch; com a marca, não repete (o fetch confere pelo index-pack). A leitura da marca usa `git config --file`, que não executa nada.
- allowWrite nas duas direções (`livres_no_sandbox` e `base_de_objetos`): entram também o `settings.local.json` do repositório e o `settings.json` do usuário, e a recusa dispara quando a pasta de estado contém ou está dentro de um caminho livre. Falha de leitura de arquivo ausente é ignorada (`suppress`), o que é o esperado. A trava passou a recusar link, como o texto declara.
- Custo e CI: o fsck roda uma vez por base, fora do sandbox, sobre cerca de 27 MB do servidor; sem workflow, imagem ou serviço novo, sem custo (`R-CUSTO`). Sem `continue-on-error`, `[skip ci]` ou teste pulado no delta (`R-VERIFY`). Os mutantes novos cobrem o operando `rc` antes da conferência do `.novo`.
- CI do head (G3): conferi `gh pr checks 1487` e os dois runs (49355135979 e 49355275215) têm `headSha` 7b3df601 e conclusão success: suíte 1 a 10, instalação 3.14, bateria (passos, 3.14, verificações longas, suíte verde), catraca (conferência), teto de pulados e árvore já provada verdes. Ficam fora, como o brief manda, `bateria (pareceres)`/`bateria (espera parecer)` e `catraca`, que esperam o parecer ou o rótulo, e os `skipping` de push na develop.

## Custo e rollback
Zero minutos de CI novos além do run do PR. Volta: `forge-copia base --desligar` apaga a base (a cópia que a usa perde os objetos, ressalva do próprio texto da função); com a conferência falhando, `--desligar` e recriar. Reverter o PR remove o modo. Não há migração nem deploy.
