<?php

namespace App\Http\Controllers;

use App\Http\Resources\TicketCommentResource;
use App\Http\Resources\TicketHistoryResource;
use App\Models\Ticket;
use App\Models\TicketStatus;
use App\Services\TicketChanges;
use App\Support\ApiException;
use App\Support\ApiInput;
use App\Support\ApiList;
use App\Support\ApiResponse;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Gate;

class TicketDiscussionController extends Controller
{
    private const SORT_COLUMNS = ['id' => 'id', 'createdAt' => 'created_at'];

    public function comments(Request $request, int $id): JsonResponse
    {
        $ticket = Ticket::findForApi($id);
        Gate::authorize('view', $ticket);

        $query = $ticket->comments()->getQuery()->with('author');
        if (Gate::denies('support', $ticket)) {
            $query->where('is_internal', false);
        }

        return ApiList::page($request, $query, self::SORT_COLUMNS, TicketCommentResource::class, 'createdAt,asc');
    }

    public function storeComment(Request $request, int $id, TicketChanges $changes): JsonResponse
    {
        $body = ApiInput::body($request);
        $internal = filter_var($body['isInternal'] ?? false, FILTER_VALIDATE_BOOLEAN, FILTER_NULL_ON_FAILURE);
        if ($internal === null) {
            throw new ApiException(422, 'INVALID_COMMENT_VISIBILITY', 'Cần chỉ định bình luận công khai hoặc ghi chú nội bộ.');
        }

        return DB::transaction(function () use ($request, $id, $body, $internal, $changes) {
            $ticket = Ticket::findForApi($id, forUpdate: true);
            Gate::authorize('view', $ticket);
            $ticket->ensureEditable();
            Gate::authorize('comment', [$ticket, $internal]);

            $actor = $request->user();
            $comment = $ticket->comments()->create([
                'author_id' => $actor->id,
                'content' => $body['content'] ?? null,
                'is_internal' => $internal,
            ]);

            if (! $internal) {
                if ($actor->id === $ticket->requester_id && $ticket->status === TicketStatus::WaitingForUser) {
                    $changes->status($ticket, $actor, TicketStatus::InProgress);
                } elseif ($actor->id !== $ticket->requester_id && $ticket->first_responded_at === null) {
                    $ticket->update(['first_responded_at' => $comment->created_at]);
                }
            }

            return ApiResponse::data(new TicketCommentResource($comment->load('author')), 201);
        });
    }

    public function history(Request $request, int $id): JsonResponse
    {
        $ticket = Ticket::findForApi($id);
        Gate::authorize('view', $ticket);

        $query = $ticket->history()->getQuery()->with('actor');

        return ApiList::page($request, $query, self::SORT_COLUMNS, TicketHistoryResource::class, 'createdAt,asc');
    }
}
