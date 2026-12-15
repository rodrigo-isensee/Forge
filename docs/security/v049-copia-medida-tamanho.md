---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-medida-tamanho
commit: cc6bd2dce618d7869207d73824cebec972dbdec8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049, PR 1502 (COPIA-LEVE-DISCO, medida da cópia), E1.2308

- ci: cc6bd2dce618d7869207d73824cebec972dbdec8 verde
Run CI 49526713931 no cc6bd2dc concluído com sucesso; `gh pr checks 1502` no head 5be2a149 (cc6bd2dc mais os pareceres de review e QA, só docs/reviews e docs/qa) todo verde, fora `bateria (espera parecer)`.

Escopo: `bin/forge_disco.py` (`tamanho_da_copia`, `cabe_na_meta`), `tests/test_forge_disco_tamanho.py`, as duas specs de `tests/mutantes/` e o fragmento do changelog, diff `36263f33..cc6bd2dc`. A função ainda não tem chamador; não lê conteúdo, não chama processo nem shell, só lista e faz `lstat`.

## Gatilhos
Gatilhos: entrada do sistema de arquivos controlável pelo dono da cópia (atalhos, nomes, corrida), medida que decide a meta de disco (D0 de 14/12).

## Achados
- A1 (recomendado) bin/forge_disco.py:43 · não explorável: troca de subpasta por atalho entre o lstat (linha 50) e o scandir faz a varredura seguir o atalho e somar fora da cópia (sonda: +8 MiB). Quem troca já escreve na cópia e infla a medida com um arquivo; sem chamador, sem leitura de conteúdo. Vira cartão.

## Sondas

## Detalhe dos achados
Conferência pedida, item a item, no cc6bd2dc (arquivo de produção idêntico ao do head), com sonda própria (`python3 -I`, cópia temporária em `$TMPDIR`):
- **Atalhos e laços:** `entrada.stat(follow_symlinks=False)` (bin/forge_disco.py:50) e a descida só em `S_ISDIR` do lstat (:59); atalho para pasta de 8 MiB fora e atalho da subpasta para a raiz: medida 4096 bytes, sem laço nem soma de fora. Laço de montagem e hardlink: chave `(st_dev, st_ino)` vista uma vez. Teste: `test_atalho_para_pasta_enorme_e_para_o_pai_nao_entra_na_conta`.
- **Caminho hostil sem shell:** nenhuma chamada de processo; nomes `-rf`, substituição de comando, crase, `;`, quebra de linha e caractere de controle medidos sem efeito (o arquivo-testemunha não foi criado). Teste: `test_nomes_estranhos_somam_como_o_du`.
- **Erro em vez de zero:** só `FileNotFoundError` é engolido, e na raiz sobe (:44-46); caminho ausente (`FileNotFoundError`), arquivo no lugar da pasta (`NotADirectoryError`), raiz que é atalho quebrado (`FileNotFoundError`) e permissão negada sobem com o caminho. Testes: `test_caminho_inexistente_da_erro_com_o_caminho`, `test_permissao_negada_em_subpasta_da_erro_com_o_caminho`. O `PermissionError` no `stat` da entrada (:50-51) sobe também, por leitura; a falta de teste dele já é o A1 do review, nas ideias.
- **Alternates forjado:** a função nunca lê `objects/info/alternates`; com ele apontando para a pasta de 8 MiB, para `/` e para `../../../fora`, a medida só cresce os blocos do próprio arquivo (8192). Teste: `test_objetos_emprestados_ficam_fora_e_os_proprios_entram`.
- **Corrida troca-por-atalho (A1):** a sonda troca `d` por atalho para a pasta de fora no instante entre o lstat e o `os.scandir(entrada.path)`; o scandir segue o atalho e a medida vai a 8417280 bytes. Caminho de ataque: só um processo do mesmo usuário com escrita na cópia; o ganho (medida inflada, `cabe_na_meta` falso, cópia recusada; varredura longa se o alvo for `/`) é o mesmo que ele obtém gravando um arquivo grande, e nada é lido nem exposto além da soma de blocos. Severidade: baixa. Correção mínima: abrir a subpasta com `os.open(..., O_RDONLY | O_DIRECTORY | O_NOFOLLOW)`, conferir `fstat` contra o `(st_dev, st_ino)` do lstat e listar pelo descritor (`os.scandir(fd)`), ou aceitar e registrar no desenho. Esforço: P. Dono: o autor do PR (cartão nas ideias). O teste `test_pasta_apagada_entre_o_stat_e_a_listagem_fica_fora` cobre a corrida de remoção, não a de troca.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, 13 testes novos rodados localmente (OK) e a sonda acima; varredura de segredos e SAST da skill ausentes no PATH (lacuna registrada; o CI roda o passo Segredo).
