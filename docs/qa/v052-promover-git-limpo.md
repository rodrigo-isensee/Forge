---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-promover-git-limpo
commit: 8a6fac937d721ca4b4d99dab3ef13b9e1f4d5b3c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-30
---
# QA: v052, etapa E900.999 (PR 1987, volta 2)

Aprovado. Delta desde 7496a1b5136733bf59333a550b63216899c08152: a busca lê o repositório declarado no `plugin.json` e traz as três branches por extenso; a promoção honesta, em clone e em worktree, sai igual, por ssh e por https.

- ci: 8a6fac937d721ca4b4d99dab3ef13b9e1f4d5b3c verde

afrouxamento real: não. O delta acrescenta recusas (endereço do `origin`, duas chaves novas e a config injetada pelo ambiente) e estreita a busca a três branches, sem tags; os passos da promoção não leem tag. Os testes mudados continuam cobrando o mesmo comportamento, e nas specs de mutantes anteriores só mudaram os trechos reescritos no script.

## Achados
- A1 (recomendado) scripts/promover-homolog.py:139 · a correção citada não resolve três casos: sem origin, origin com duas url e url definida na config do usuário. A recusa para certo; falta a mensagem apontar git remote add ou a chave remote.origin.url.
- A2 (recomendado) scripts/promover-homolog.py:105 · segue aberto: a falha da busca não diz a causa, e agora inclui o remoto sem uma das três branches e o esquema do endereço em maiúsculas.
- A3 (recomendado) scripts/promover-homolog.py:62 · segue aberto: o script depende do bin/forge-check vizinho; avaliar incluí-lo onde o forge-fechar confere os bytes do auxiliar.

## Achados da volta anterior
- Fonte do ambiente para `GIT_SSH_COMMAND`: resolvido pelo guia, que diz onde gravar o comando.
- Conferência e busca com conjuntos de config diferentes: resolvido; as três chaves recusadas param também quando vêm do ambiente.
- Causa da falha da busca e dependência do vizinho: seguem, acima.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| a busca só lê o repositório do projeto | CT-12, CT-13 | config da cópia, include, worktree, ambiente, formato antigo de remoto | passou |
| só as três branches, por extenso | CT-14 | mapa da config trocado, vazio ou negativo; tags | passou |
| forma do endereço | CT-15 | ssh, https e curta aceitas; outro servidor, porta, esquema e caracteres fora da forma recusados | passou |
| busca por https de ponta a ponta | CT-16 | com e sem credencial; proxy definido na cópia | passou |
| mensagem com causa e correção | CT-17 | cada recusa, com a correção aplicada ao pé da letra | passou com A1 e A2 |
| promoção honesta | CT-18 | clone e worktree | passou |

## Cenários e resultado real
Repositório, casa, remoto, `ssh`, `gh` e servidores descartáveis. Nenhuma promoção de verdade e nenhum grupo de remotos que inclua o próprio remoto.

- CT-12 a CT-14: testes novos do módulo. Sondas à parte: `remotes.origin`, `remote.origin.vcs` e `fetch.bundleURI` pelas duas formas de injetar config no ambiente param com código 1 e stdout vazio; depois da busca, só as três refs remotas.
- CT-15: com o git real, a forma curta sem usuário e a grafia com maiúsculas no servidor passam. Endereço com CR ou byte fora do UTF-8, http local e outro servidor ou porta são recusados. A porta alternativa de ssh do provedor e um `origin` por http também passam a ser recusados: é restrição, não afrouxamento.
- CT-16: servidor https local com `git http-backend`, atrás de um proxy local posto na config do usuário de teste. Clone e worktree saem com 0 e a mesma saída. Com o proxy trocado na config da cópia (geral, por remoto e por URL), a busca segue no servidor do usuário; o git comum, na mesma cópia, vai ao outro. Credencial no endereço e pelo ajudante do usuário funcionam; senha errada sai com 1 sem aparecer na saída.
- CT-17: a correção resolve o endereço trocado no remoto e o formato antigo de remoto. Não resolve os três casos de A1.
- CT-18: clone e worktree com o mesmo código, stdout e stderr.

## Vermelho antes do verde
```
vermelho: base=7496a1b51367 head=8a6fac937d72 módulos=test_promover_git_limpo (restrito por --modulos)
revertidos à base: changelog.d/v052-promover-git-limpo.md, docs/promocao-integrador.md, docs/qa/v052-promover-git-limpo.md, docs/reviews/v052-promover-git-limpo.md, docs/security/v052-promover-git-limpo.md, scripts/promover-homolog.py
BuscaDoRepositorioCerto.test_endereco_trocado_e_recusado_venha_de_onde_vier · H=ok · B=falha · prova (asserção)
BuscaDoRepositorioCerto.test_mapa_de_branches_da_copia_nao_vale · H=ok · B=falha · prova (asserção)
MesmoGit.test_busca_que_falha_para_com_o_comando_e_a_correcao · H=ok · B=falha · prova (asserção)
MesmoGit.test_grupo_com_o_nome_do_remoto_e_recusado_venha_de_onde_vier · H=ok · B=falha · prova (asserção)
MesmoGit.test_outra_chave_que_desvia_a_busca_e_recusada · H=ok · B=falha · prova (asserção)
FormaDoEndereco.test_https_e_ssh_do_repositorio_passam · H=ok · B=erro · prova (API ausente)
FormaDoEndereco.test_o_que_o_git_le_de_outro_jeito_para · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=8; prova (API ausente)=2; prova (asserção)=5
```
Os oito restantes guardam o que a base do delta já tinha. Rodada como root.

## Suíte e mutação
- `tests.test_promover_git_limpo` local: 15 testes, OK.
- Suíte e mutação são as do CI no head: partes 1 a 10 e as cinco specs do diff em `pass`; só `bateria (espera parecer)` pendente.
- `forge-mutante --cobertura --base 7496a1b51367`: as três linhas de guarda mudadas estão cobertas e três linhas das specs anteriores saem isentas, com motivo.
